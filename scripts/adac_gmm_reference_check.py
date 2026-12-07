"""Re-fit selected GMM and compare to archived full-cohort K3 labels."""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest, load


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--features', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--reference-labels', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--k', type=int, required=True)
    p.add_argument('--covariance', choices=['spherical', 'diag', 'tied', 'full'], required=True)
    p.add_argument('--drop-feature', default=None)
    p.add_argument('--reg-covar', type=float, default=1e-6)
    args = p.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    x, cols = load(args.features, args.cohort)
    if args.drop_feature:
        x = np.delete(x, cols.index(args.drop_feature), axis=1)
    labels = np.load(args.reference_labels)
    if len(labels) != len(x):
        raise ValueError('Archived labels do not match feature row count')
    idx = np.random.default_rng(74110).choice(len(x), 100000, replace=False)
    z = RobustScaler().fit_transform(x[idx])
    with threadpool_limits(limits=3):
        m = GaussianMixture(n_components=args.k, covariance_type=args.covariance,
                            n_init=3, max_iter=300, random_state=492, reg_covar=args.reg_covar).fit(z)
        result = {'k': args.k, 'covariance': args.covariance, 'bic': m.bic(z),
                  'ari_archived_k3': adjusted_rand_score(labels[idx], m.predict(z)),
                  'converged': bool(m.converged_), 'drop_feature': args.drop_feature,
                  'reg_covar': args.reg_covar, 'feature_sha256': digest(args.features),
                  'reference_labels_sha256': digest(args.reference_labels),
                  'warning': 'Reference labels must be verified against the archived feature row order and manifest.'}
    args.out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
