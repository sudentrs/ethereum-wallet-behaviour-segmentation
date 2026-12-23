"""Descriptive matched-estimator diagnosis on the three Week 3 samples."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest
from adac_week1_refit import index_hash, split_indices


def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matrix',type=Path,required=True)
    p.add_argument('--week3-settings',type=Path,required=True)
    p.add_argument('--week3-jaccard',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    meta=json.loads(args.week3_settings.read_text(encoding='utf-8'))
    if digest(args.matrix)!=meta['matrix_sha256']:raise ValueError('Week 3 matrix hash mismatch')
    x=np.load(args.matrix,mmap_mode='r');j=pd.read_csv(args.week3_jaccard)
    args.out.mkdir(parents=True,exist_ok=False);rows=[]
    holdout,_=split_indices(len(x),70492)
    with threadpool_limits(limits=3):
        for sample_seed in (74110,74111,74112):
            ix=np.random.default_rng(sample_seed).choice(len(x),100000,replace=False)
            if index_hash(ix)!=meta['sample_index_hashes'][str(sample_seed)]:raise ValueError('Week 3 sample mismatch')
            z=RobustScaler().fit_transform(np.asarray(x[ix]))
            mb=MiniBatchKMeans(n_clusters=3,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(z)
            mbsize=np.bincount(mb.labels_,minlength=3)
            sub=j[(j.sample_seed==sample_seed)&(j.k==3)].sort_values('cluster')
            if not np.array_equal(mbsize,sub.reference_size.to_numpy()):raise ValueError('Week 3 reference sizes differ')
            for seed in (492,493,494):
                full=KMeans(n_clusters=3,n_init=10,max_iter=300,algorithm='lloyd',random_state=seed).fit(z)
                rows.append(dict(sample_seed=sample_seed,lloyd_seed=seed,sample_hash=index_hash(ix),
                    sample_overlap_primary_holdout=int(np.intersect1d(ix,holdout).size),
                    minibatch_cluster_sizes=json.dumps(mbsize.tolist()),lloyd_cluster_sizes=json.dumps(np.bincount(full.labels_,minlength=3).tolist()),
                    minibatch_inertia=float(mb.inertia_),lloyd_inertia=float(full.inertia_),
                    relative_inertia=(float(full.inertia_)-float(mb.inertia_))/float(mb.inertia_),
                    ari_in_sample=adjusted_rand_score(mb.labels_,full.labels_)))
                print(f'sample {sample_seed} lloyd seed {seed}',flush=True)
    pd.DataFrame(rows).to_csv(args.out/'week3_sample_estimator_comparison.csv',index=False)
    (args.out/'README.md').write_text('''# Week 3 estimator bridge\n\nReconstructed the three Week 3 100k samples, verified their index hashes and MiniBatch reference cluster sizes, and compared their MiniBatch and Lloyd K3 labels on the same training rows with the same fitted scaler. This is an in-sample diagnostic, not a held-out validation or a Lloyd bootstrap/prediction-strength experiment. Samples overlap each other and the Week 1 primary holdout. The reference-size check is not a complete verification of reference labels.\n''',encoding='utf-8')


if __name__=='__main__':run()
