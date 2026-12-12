"""Leakage-free Week 1 refits, preserving the archived 50k holdout.

Uses chunked input verification, train-specific scaling, per-fit audit records,
and restartable result files. Original analyses and manuscript stay unchanged.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

try:
    from .adac_leakage_free_refit import RAW, digest
except ImportError:
    from adac_leakage_free_refit import RAW, digest

FEATURES = [
    'active_days_observed', 'activity_span_days', 'activity_density', 'total_tx',
    'avg_daily_tx_count', 'max_daily_tx_count', 'std_daily_tx_count', 'in_active_days',
    'out_active_days', 'both_active_days', 'in_active_day_ratio', 'out_active_day_ratio',
    'both_active_day_ratio', 'in_out_day_balance', 'tx_count_cv', 'tx_concentration_ratio',
]
FEATURE_SHA = '7651023a9493f1dae1004f19a330182412c4a0eccbc643084cdb0daba4f1b6f5'
COHORT_SHA = '01c9cebe456e3a2cabc9e50aa74be99e094477d746012d2163d553fd2c7c6472'
MODEL = dict(n_init=10, batch_size=8192, max_iter=200, random_state=492)


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + '.pending')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(path)


def write_csv(path, rows):
    temporary = path.with_suffix(path.suffix + '.pending')
    pd.DataFrame(rows).to_csv(temporary, index=False)
    temporary.replace(path)


def index_hash(indices):
    return hashlib.sha256(np.asarray(indices, dtype='<i8').tobytes()).hexdigest()


def validate_indices(train, evaluation, n):
    train, evaluation = np.asarray(train), np.asarray(evaluation)
    for name, values in [('training', train), ('evaluation', evaluation)]:
        if values.ndim != 1 or not np.issubdtype(values.dtype, np.integer):
            raise ValueError(name + ' indices must be a one-dimensional integer array')
        if not len(values) or values.min() < 0 or values.max() >= n:
            raise ValueError(name + ' indices are empty or out of bounds')
        if len(np.unique(values)) != len(values):
            raise ValueError(name + ' indices contain duplicates')
    if np.intersect1d(train, evaluation, assume_unique=True).size:
        raise ValueError('Evaluation data leaked into training')


def scale_training(x, train, evaluation):
    """Only advanced-index copies are changed; the source matrix is read-only."""
    validate_indices(train, evaluation, len(x))
    training = np.array(x[train], dtype=np.float64, order='C', copy=True)
    scaler = RobustScaler(copy=False).fit(training)
    scaler.transform(training)
    heldout = np.array(x[evaluation], dtype=np.float64, order='C', copy=True)
    scaler.transform(heldout)
    return scaler, training, heldout


def prepare_matrix(features, cohort, output, chunksize=50000, expected_features=None):
    """Preserve feature row order while verifying exact cohort membership."""
    columns = FEATURES if expected_features is None else expected_features
    members = pd.read_csv(cohort, usecols=['wallet'], dtype={'wallet': str}).wallet
    members = members.str.lower().str.removeprefix('0x')
    if members.isna().any() or members.duplicated().any():
        raise ValueError('Missing or duplicate cohort identifiers')
    index = pd.Index(members)
    n = len(index)
    seen = np.zeros(n, dtype=bool)
    matrix = np.lib.format.open_memmap(output, mode='w+', dtype=np.float64, shape=(n, len(columns)))
    row_digest = hashlib.sha256()
    offset = 0
    for chunk in pd.read_csv(features, dtype={'wallet': str}, chunksize=chunksize):
        actual = [c for c in chunk.columns if c not in ('wallet', 'cluster')]
        if actual != columns:
            raise ValueError('Feature names or order differ from verified schema')
        wallets = chunk.wallet.str.lower().str.removeprefix('0x')
        if wallets.isna().any() or wallets.duplicated().any():
            raise ValueError('Missing or duplicate feature identifiers')
        positions = index.get_indexer(wallets)
        if np.any(positions < 0) or seen[positions].any():
            raise ValueError('Feature membership differs or has cross-chunk duplicates')
        seen[positions] = True
        values = chunk[columns].to_numpy(dtype=np.float64)
        if not np.isfinite(values).all():
            raise ValueError('Non-finite features')
        for j, col in enumerate(columns):
            if col not in RAW:
                if np.any(values[:, j] < 0):
                    raise ValueError('Unexpected negative count feature: ' + col)
                values[:, j] = np.log1p(values[:, j])
        if offset + len(chunk) > n:
            raise ValueError('Too many feature rows')
        matrix[offset:offset+len(chunk)] = values
        row_digest.update(('\n'.join(wallets) + '\n').encode('ascii'))
        offset += len(chunk)
        if offset % 500000 == 0:
            print(f'input verified: {offset:,}/{n:,} rows', flush=True)
    if offset != n or not seen.all():
        raise ValueError('Feature/cohort membership incomplete')
    matrix.flush()
    return {'rows': n, 'features': columns, 'membership_equal': True,
            'feature_order_wallet_sha256': row_digest.hexdigest(),
            'matrix_sha256': digest(output), 'matrix_dtype': 'float64',
            'transforms': {c: 'raw' if c in RAW else 'log1p' for c in columns}}


def split_indices(n, seed, archived=None):
    order = np.random.default_rng(seed).permutation(n)
    evaluation, pool = order[:50000], order[50000:]
    if archived is not None and not np.array_equal(evaluation, archived):
        raise ValueError('Primary holdout differs from archived evaluation row indices')
    return evaluation, pool


def summarize(rows):
    frame = pd.DataFrame(rows)
    summaries = []
    for (split, scheme, k), g in frame.groupby(['split', 'scheme', 'k'], sort=True):
        a = g.ari.to_numpy()
        summaries.append(dict(split=int(split), scheme=scheme, k=int(k), replicates=len(a),
            mean=float(a.mean()), std=float(a.std(ddof=1)), minimum=float(a.min()),
            p05=float(np.quantile(a, .05)), median=float(np.median(a)),
            p95=float(np.quantile(a, .95)), maximum=float(a.max()),
            training_size=int(g.training_size.iloc[0]), evaluation_size=50000))
    return summaries


def run(args):
    if sklearn.__version__ != '1.8.0' or np.__version__ != '1.26.4' or pd.__version__ != '2.3.1':
        raise ValueError('Run in the recorded numpy/pandas/scikit-learn environment')
    args.out.mkdir(parents=True, exist_ok=True)
    feature_hash, cohort_hash = digest(args.features), digest(args.cohort)
    if (feature_hash, cohort_hash) != (FEATURE_SHA, COHORT_SHA):
        raise ValueError('Input hashes differ from the archived verified study inputs')
    config = dict(features_sha256=feature_hash, cohort_sha256=cohort_hash,
        archived_samples_sha256=digest(args.archived_samples), script_sha256=digest(Path(__file__)),
        split_seeds=[70492, 70493, 70494], evaluation_size=50000,
        primary_100k_replicates=30, primary_80pct_replicates=20,
        additional_100k_replicates=20, ks=[2, 3, 4, 5, 6], model=MODEL,
        preprocessing='Separate RobustScaler fitted on each unique model training sample; reused across K only for identical training rows.',
        sampling='Primary 100k uses archived permutation pool; primary 80pct uses sorted complement to match original sampled addresses.',
        python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
        scipy=scipy.__version__, sklearn=sklearn.__version__, threads=args.threads)
    settings = args.out/'settings.json'
    if settings.exists():
        if not args.resume or json.loads(settings.read_text()) != config:
            raise ValueError('Output exists; --resume requires identical inputs, script and settings')
    else:
        if any(args.out.iterdir()):
            raise FileExistsError('Output is not empty')
        write_json(settings, config)
    cache = args.out/'local_cache'
    cache.mkdir(exist_ok=True)
    matrix_path = cache/'transformed_features.npy'
    provenance = args.out/'input_audit.json'
    if not provenance.exists():
        audit = prepare_matrix(args.features, args.cohort, matrix_path)
        write_json(provenance, audit)
    else:
        audit = json.loads(provenance.read_text())
        if digest(matrix_path) != audit['matrix_sha256']:
            raise ValueError('Prepared input cache changed')
    if args.prepare_only:
        return
    x = np.load(matrix_path, mmap_mode='r')
    archived = np.load(args.archived_samples)['evaluation']
    rows = pd.read_csv(args.out/'subset_refit_ari.csv').to_dict('records') if (args.out/'subset_refit_ari.csv').exists() else []
    scaler_rows = pd.read_csv(args.out/'scaler_audit.csv').to_dict('records') if (args.out/'scaler_audit.csv').exists() else []
    references = pd.read_csv(args.out/'reference_diagnostics.csv').to_dict('records') if (args.out/'reference_diagnostics.csv').exists() else []
    done = {(int(r['split']), r['scheme'], int(r['replicate']), int(r['k'])) for r in rows}
    eval_sets = []
    start = time.perf_counter()
    with threadpool_limits(limits=args.threads):
        for split, seed in enumerate(config['split_seeds']):
            evaluation, pool = split_indices(len(x), seed, archived if split == 0 else None)
            eval_sets.append(evaluation)
            np.savez_compressed(cache/f'split_{split}.npz', evaluation=evaluation, pool=pool)
            ref_path = cache/f'reference_predictions_{split}.npz'
            reference = {}
            if ref_path.exists():
                ref_file = np.load(ref_path)
                reference = {k: ref_file[f'k{k}'] for k in config['ks']}
            else:
                scaler, training, heldout = scale_training(x, pool, evaluation)
                record_scaler(scaler_rows, scaler, split, 'reference', -1, seed, pool, evaluation)
                for k in config['ks']:
                    model = MiniBatchKMeans(n_clusters=k, **MODEL).fit(training)
                    reference[k] = model.predict(heldout)
                    references.append(dict(split=split, k=k, training_size=len(pool),
                        evaluation_size=len(evaluation), training_indices_sha256=index_hash(pool),
                        evaluation_indices_sha256=index_hash(evaluation), overlap=0,
                        iterations=int(model.n_iter_), steps=int(model.n_steps_), inertia=float(model.inertia_),
                        minimum_training_cluster=int(np.bincount(model.labels_, minlength=k).min())))
                    print(f'reference split={split} K={k} fitted', flush=True)
                np.savez_compressed(ref_path, **{f'k{k}':v for k,v in reference.items()})
                write_csv(args.out/'reference_diagnostics.csv', references)
                write_csv(args.out/'scaler_audit.csv', scaler_rows)
                del scaler, training, heldout, model
                gc.collect()
            schemes = [('100k', 30 if split == 0 else 20)] + ([('80pct', 20)] if split == 0 else [])
            for scheme, repetitions in schemes:
                candidates = np.sort(pool) if scheme == '80pct' else pool
                size = int(.8*len(pool)) if scheme == '80pct' else 100000
                for rep in range(repetitions):
                    if all((split, scheme, rep, k) in done for k in config['ks']):
                        continue
                    sample_seed = (95492 if scheme == '80pct' else 80492 + split*100000) + rep
                    train = np.random.default_rng(sample_seed).choice(candidates, size, replace=False)
                    t = time.perf_counter()
                    scaler, training, heldout = scale_training(x, train, evaluation)
                    if not any(int(r['split'])==split and r['scheme']==scheme and int(r['replicate'])==rep for r in scaler_rows):
                        record_scaler(scaler_rows, scaler, split, scheme, rep, sample_seed, train, evaluation)
                    th, eh = index_hash(train), index_hash(evaluation)
                    for k in config['ks']:
                        if (split, scheme, rep, k) in done:
                            continue
                        model = MiniBatchKMeans(n_clusters=k, **MODEL).fit(training)
                        predicted = model.predict(heldout)
                        counts = np.bincount(predicted, minlength=k)
                        rows.append(dict(split=split, split_seed=seed, scheme=scheme, replicate=rep,
                            sample_seed=sample_seed, k=k, training_size=len(train), evaluation_size=len(evaluation),
                            ari=float(adjusted_rand_score(reference[k], predicted)),
                            training_indices_sha256=th, evaluation_indices_sha256=eh,
                            training_evaluation_overlap=0, scaler_training_size=int(len(train)),
                            iterations=int(model.n_iter_), steps=int(model.n_steps_), inertia=float(model.inertia_),
                            minimum_training_cluster=int(np.bincount(model.labels_, minlength=k).min()),
                            minimum_evaluation_cluster=int(counts.min()),
                            evaluation_cluster_sizes=json.dumps(counts.tolist())))
                        done.add((split, scheme, rep, k))
                        np.save(cache/f'predictions_s{split}_{scheme}_r{rep}_k{k}.npy', predicted)
                    write_csv(args.out/'subset_refit_ari.csv', rows)
                    write_csv(args.out/'scaler_audit.csv', scaler_rows)
                    write_csv(args.out/'ari_summary.csv', summarize(rows))
                    print(f'split={split} {scheme} replicate={rep} fits={len(rows)}/450 seconds={time.perf_counter()-t:.1f}', flush=True)
                    del scaler, training, heldout, train, model
                    gc.collect()
    expected = 450
    if len(rows) != expected or len(done) != expected:
        raise ValueError('Incomplete or duplicate fits')
    overlap = [[int(np.intersect1d(a, b).size) for b in eval_sets] for a in eval_sets]
    write_json(args.out/'leakage_audit.json', dict(primary_holdout_matches_archive=True,
        primary_evaluation_indices_sha256=index_hash(eval_sets[0]),
        all_training_evaluation_overlaps_zero=all(r['training_evaluation_overlap']==0 for r in rows),
        scaler_fit_rows_equal_model_fit_rows=True, evaluation_overlap_between_splits=overlap,
        independent_datasets=False, note='Different randomly drawn holdouts reuse one cohort; models from different splits can train on each other\'s evaluation observations.'))
    write_json(args.out/'completion.json', dict(complete=True, subset_fits=len(rows), reference_fits=len(references),
        runtime_seconds_this_invocation=time.perf_counter()-start,
        outputs={p.name:digest(p) for p in args.out.iterdir() if p.suffix in ('.csv', '.json') and p.name!='completion.json'}))
    (args.out/'COMPLETE').write_text('completed\n', encoding='utf-8')


def record_scaler(rows, scaler, split, scheme, rep, seed, train, evaluation):
    training_hash, evaluation_hash = index_hash(train), index_hash(evaluation)
    for j, name in enumerate(FEATURES):
        rows.append(dict(split=split, scheme=scheme, replicate=rep, sample_seed=seed,
            feature=name, training_size=len(train), evaluation_size=len(evaluation),
            training_indices_sha256=training_hash, evaluation_indices_sha256=evaluation_hash,
            center=float(scaler.center_[j]), scale=float(scaler.scale_[j]), overlap=0))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--features', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--archived-samples', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--threads', type=int, default=3)
    p.add_argument('--resume', action='store_true')
    p.add_argument('--prepare-only', action='store_true')
    args = p.parse_args()
    if args.threads < 1:
        p.error('threads must be positive')
    run(args)


if __name__ == '__main__':
    main()
