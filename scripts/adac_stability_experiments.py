"""ADAC exploratory GMM/BIC, bootstrap Jaccard and prediction strength."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import load


def model(k, seed):
    return MiniBatchKMeans(n_clusters=k, n_init=10, batch_size=8192, max_iter=200, random_state=seed)


def prediction_strength(a, b, k):
    tab = np.zeros((k, k), dtype=np.int64)
    np.add.at(tab, (a, b), 1)
    n = tab.sum(axis=1)
    if np.any(n < 2):
        return float('nan')
    return float(np.min((tab * (tab - 1)).sum(axis=1) / (n * (n - 1))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--features', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--sample-size', type=int, default=100000)
    p.add_argument('--replicates', type=int, default=10)
    p.add_argument('--threads', type=int, default=3)
    p.add_argument('--drop-feature', default=None)
    p.add_argument('--reg-covar', type=float, default=1e-6)
    p.add_argument('--gmm-only', action='store_true')
    p.add_argument('--stability-only', action='store_true')
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    x, cols = load(args.features, args.cohort)
    if args.drop_feature:
        j = cols.index(args.drop_feature)
        x = np.delete(x, j, axis=1)
        cols.pop(j)
    rng = np.random.default_rng(74110)
    idx = rng.choice(len(x), args.sample_size, replace=False)
    x = x[idx]
    settings = {'sample_size': len(x), 'sample_seed': 74110, 'replicates': args.replicates,
                'features': cols, 'sklearn': sklearn.__version__, 'reg_covar': args.reg_covar,
                'feature_sha256': hashlib.sha256(args.features.read_bytes()).hexdigest(),
                'bootstrap': 'within sample; duplicates retained in fit, unique sampled rows for Jaccard',
                'prediction_strength': 'independent half splits; minimum pairwise coassignment within test-fitted clusters'}
    (args.out / 'settings.json').write_text(json.dumps(settings, indent=2), encoding='utf-8')
    with threadpool_limits(limits=args.threads):
        scaler = RobustScaler().fit(x)
        z = scaler.transform(x)
        reference = model(3, 492).fit_predict(z)
        rows = []
        for k in ([] if args.stability_only else range(2, 7)):
            for cov in ('spherical', 'diag', 'tied', 'full'):
                m = GaussianMixture(n_components=k, covariance_type=cov, n_init=3,
                                    max_iter=300, random_state=492, reg_covar=args.reg_covar).fit(z)
                rows.append({'k': k, 'covariance': cov, 'bic': m.bic(z),
                             'ari_to_sample_k3': adjusted_rand_score(reference, m.predict(z)),
                             'converged': bool(m.converged_), 'iterations': int(m.n_iter_)})
                pd.DataFrame(rows).to_csv(args.out / 'gmm_bic.csv', index=False)
                print(f'GMM K={k} {cov}: BIC={rows[-1]["bic"]:.1f} converged={m.converged_}', flush=True)
        if args.gmm_only:
            (args.out / 'COMPLETE').write_text('completed\n', encoding='utf-8')
            return
        jr, pr = [], []
        for k in range(2, 7):
            ref = model(k, 492).fit_predict(z)
            for rep in range(args.replicates):
                rr = np.random.default_rng(75000 + rep)
                boot = rr.integers(0, len(x), size=len(x))
                unique = np.unique(boot)
                sc = RobustScaler().fit(x[boot])
                mb = model(k, 492).fit(sc.transform(x[boot]))
                predicted = mb.predict(sc.transform(x[unique]))
                counts = np.zeros((k, k), dtype=np.int64)
                np.add.at(counts, (ref[unique], predicted), 1)
                for i in range(k):
                    denom = counts[i].sum() + counts.sum(axis=0) - counts[i]
                    scores = np.divide(counts[i], denom, out=np.zeros(k, dtype=float), where=denom > 0)
                    jr.append({'k': k, 'replicate': rep, 'cluster': i,
                               'jaccard': float(scores.max()) if counts[i].sum() else float('nan')})
                split = rr.permutation(len(x)); train, test = np.array_split(split, 2)
                st = RobustScaler().fit(x[train]); sv = RobustScaler().fit(x[test])
                mt = model(k, 492).fit(st.transform(x[train]))
                mv = model(k, 492).fit(sv.transform(x[test]))
                test_labels = mv.predict(sv.transform(x[test]))
                pred = mt.predict(st.transform(x[test]))
                pr.append({'k': k, 'replicate': rep, 'prediction_strength': prediction_strength(test_labels, pred, k)})
                pd.DataFrame(jr).to_csv(args.out / 'bootstrap_jaccard.csv', index=False)
                pd.DataFrame(pr).to_csv(args.out / 'prediction_strength.csv', index=False)
                print(f'stability K={k} replicate={rep}', flush=True)
    (args.out / 'COMPLETE').write_text('completed\n', encoding='utf-8')


if __name__ == '__main__':
    main()
