"""Matched K3 subset and seed comparison against separate Lloyd/archive references."""
import argparse
import gc
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from adac_week1_refit import (COHORT_SHA, FEATURE_SHA, digest, index_hash,
                              prepare_matrix, scale_training, split_indices)

ARCHIVE_SHA = 'efb7359b926ceaa3497a2aa16c318b95919c22d7592a4e5649493dc472e633e4'


def fit(train, seed):
    return KMeans(n_clusters=3, init='k-means++', n_init=10, max_iter=300,
                  algorithm='lloyd', random_state=seed).fit(train)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--features', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--archive-labels', type=Path, required=True)
    p.add_argument('--archived-samples', type=Path, required=True)
    p.add_argument('--week1', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--threads', type=int, default=3)
    args = p.parse_args()
    if (digest(args.features), digest(args.cohort), digest(args.archive_labels)) != (FEATURE_SHA, COHORT_SHA, ARCHIVE_SHA):
        raise ValueError('Input hash mismatch')
    args.out.mkdir(parents=True, exist_ok=False)
    cache = args.out / 'local_cache'
    cache.mkdir()
    matrix_path = cache / 'transformed.npy'
    audit = prepare_matrix(args.features, args.cohort, matrix_path)
    if audit['matrix_sha256'] != '8d294f4c54eb837549db76daf73fcb03ba4973a94a363c876f41fed693e3a20e':
        raise ValueError('Transformed matrix differs from Week 1')
    x = np.load(matrix_path, mmap_mode='r')
    with np.load(args.archived_samples) as a:
        evaluation, pool = split_indices(len(x), 70492, a['evaluation'])
    archive = np.load(args.archive_labels)[evaluation]
    rows_old = pd.read_csv(args.week1)
    old = rows_old[(rows_old['split'] == 0) & (rows_old.scheme == '100k') & (rows_old.k == 3)].sort_values('replicate')
    if len(old) != 30:
        raise ValueError('Expected 30 primary 100k K3 fits')
    settings = dict(features_sha256=FEATURE_SHA, cohort_sha256=COHORT_SHA,
        archive_labels_sha256=ARCHIVE_SHA, transformed_matrix_sha256=audit['matrix_sha256'],
        evaluation_indices_sha256=index_hash(evaluation), archive_reference='original full-cohort MiniBatchKMeans; saw evaluation features',
        lloyd_reference='full non-evaluation pool; train-only robust scaling; seed 492',
        optimizer='sklearn KMeans algorithm=lloyd n_init=10 max_iter=300', seeds=[492,493,494],
        subset_count=30, subset_size=100000, threads=args.threads)
    (args.out/'settings.json').write_text(json.dumps(settings,indent=2),encoding='utf-8')
    rows=[]
    with threadpool_limits(limits=args.threads):
        start=time.perf_counter()
        refsc, train, test = scale_training(x, pool, evaluation)
        reference_model=fit(train,492)
        ref_labels=reference_model.predict(test)
        np.save(cache/'lloyd_reference.npy',ref_labels)
        ref_centers=reference_model.cluster_centers_.copy()
        print(f'Lloyd reference completed in {time.perf_counter()-start:.1f}s',flush=True)
        del train,test,reference_model
        gc.collect()
        for _, previous in old.iterrows():
            rep=int(previous.replicate);seed=int(previous.sample_seed)
            sample=np.random.default_rng(seed).choice(pool,100000,replace=False)
            if index_hash(sample)!=previous.training_indices_sha256 or index_hash(evaluation)!=previous.evaluation_indices_sha256:
                raise ValueError(f'Subset or holdout mismatch for replicate {rep}')
            scaler, train, test=scale_training(x,sample,evaluation)
            for random_seed in (492,493,494):
                start=time.perf_counter(); m=fit(train,random_seed); labels=m.predict(test)
                # Compare centroids after both are expressed using the reference scaler.
                common=refsc.transform(scaler.inverse_transform(m.cluster_centers_))
                cost=((ref_centers[:,None,:]-common[None,:,:])**2).sum(axis=2)
                r,c=linear_sum_assignment(cost); mapping=np.empty(3,dtype=int);mapping[c]=r
                mapped=mapping[labels]
                np.savez_compressed(cache/f'pred_r{rep}_s{random_seed}.npz',labels=labels,mapped=mapped,centers_common=common,mapping=mapping)
                rows.append(dict(replicate=rep,sample_seed=seed,optimizer_seed=random_seed,
                    training_size=len(sample),holdout_size=len(evaluation),train_hash=index_hash(sample),
                    evaluation_hash=index_hash(evaluation),ari_lloyd_reference=adjusted_rand_score(ref_labels,labels),
                    ari_archive_reference=adjusted_rand_score(archive,labels),week1_minibatch_ari=float(previous.ari),
                    inertia=float(m.inertia_),iterations=int(m.n_iter_),training_min_cluster=int(np.bincount(m.labels_,minlength=3).min()),
                    elapsed_seconds=time.perf_counter()-start))
                pd.DataFrame(rows).to_csv(args.out/'run_results.csv',index=False)
                print(f'rep={rep} seed={random_seed} ARI={rows[-1]["ari_lloyd_reference"]:.4f}',flush=True)
            del train,test,scaler,m
            gc.collect()
    pd.DataFrame(rows).to_csv(args.out/'run_results.csv',index=False)
    (args.out/'COMPLETE').write_text('complete\n',encoding='utf-8')


if __name__=='__main__':
    main()
