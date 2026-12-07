"""Evaluate subset stability using a held-out cohort and train-only scaling."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

RAW = {'activity_density', 'in_active_day_ratio', 'out_active_day_ratio',
       'both_active_day_ratio', 'in_out_day_balance', 'tx_count_cv', 'tx_concentration_ratio'}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def load(features, cohort):
    frame = pd.read_csv(features, dtype={'wallet': str})
    members = pd.read_csv(cohort, dtype={'wallet': str})['wallet']
    normalize = lambda s: s.str.lower().str.removeprefix('0x')
    wallets = normalize(frame.wallet)
    members = normalize(members)
    if wallets.isna().any() or members.isna().any() or wallets.duplicated().any() or members.duplicated().any():
        raise ValueError('Missing or duplicate wallet identifiers')
    if len(wallets) != len(members) or not pd.Index(wallets).isin(members).all():
        raise ValueError('Feature and cohort membership differs; stop and verify provenance')
    cols = [c for c in frame.columns if c not in ('wallet', 'cluster')]
    if len(cols) != 16:
        raise ValueError('Expected exactly 16 features')
    x = frame[cols].to_numpy(dtype=np.float64)
    if not np.isfinite(x).all():
        raise ValueError('Non-finite input')
    for j, col in enumerate(cols):
        if col not in RAW:
            if np.any(x[:, j] < 0):
                raise ValueError('Unexpected negative count feature: ' + col)
            x[:, j] = np.log1p(x[:, j])
    return x, cols


def fit_predict(x, train, evaluation, k, seed):
    if np.intersect1d(train, evaluation).size:
        raise ValueError('Evaluation data leaked into training')
    scaler = RobustScaler().fit(x[train])
    model = MiniBatchKMeans(n_clusters=k, n_init=10, batch_size=8192,
                            max_iter=200, random_state=seed)
    model.fit(scaler.transform(x[train]))
    return model.predict(scaler.transform(x[evaluation]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--features', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--evaluation-size', type=int, default=50000)
    p.add_argument('--subset-size', type=int, default=100000)
    p.add_argument('--replicates', type=int, default=20)
    p.add_argument('--ks', default='2,3,4,5,6')
    p.add_argument('--seed', type=int, default=70492)
    p.add_argument('--threads', type=int, default=3)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    x, cols = load(args.features, args.cohort)
    rng = np.random.default_rng(args.seed)
    order = rng.permutation(len(x))
    evaluation, pool = order[:args.evaluation_size], order[args.evaluation_size:]
    if not len(evaluation) or args.subset_size > len(pool) or args.replicates < 1:
        raise ValueError('Invalid evaluation/subset size or replicate count')
    np.savez_compressed(args.out / 'split_indices.npz', evaluation=evaluation, pool=pool)
    config = {'features_sha256': digest(args.features), 'cohort_sha256': digest(args.cohort),
              'feature_names': cols, 'rows': len(x), 'evaluation_size': len(evaluation),
              'subset_size': args.subset_size, 'replicates': args.replicates, 'seed': args.seed,
              'sklearn': sklearn.__version__, 'reference': 'all nonevaluation rows',
              'scaling': 'separate robust scaler fitted on each model training set'}
    (args.out / 'settings.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    rows = []
    with threadpool_limits(limits=args.threads):
        for k in map(int, args.ks.split(',')):
            reference = fit_predict(x, pool, evaluation, k, 492)
            for rep in range(args.replicates):
                sample_seed = args.seed + 10000 + rep
                sample = np.random.default_rng(sample_seed).choice(pool, args.subset_size, replace=False)
                labels = fit_predict(x, sample, evaluation, k, 492)
                rows.append({'k': k, 'replicate': rep, 'sample_seed': sample_seed,
                             'ari': adjusted_rand_score(reference, labels)})
                pd.DataFrame(rows).to_csv(args.out / 'subset_refit_ari.csv', index=False)
                print(f'K={k} replicate={rep} ARI={rows[-1]["ari"]:.6f}', flush=True)
    (args.out / 'COMPLETE').write_text('completed\n', encoding='utf-8')


if __name__ == '__main__':
    main()
