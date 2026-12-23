"""Compare matched-sample MiniBatch and Lloyd predictions with common scaling."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
from adac_week1_refit import index_hash, scale_training, split_indices


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--week1',type=Path,required=True)
    p.add_argument('--archived-samples',type=Path,required=True)
    args=p.parse_args();root=args.run_dir
    if not (root/'COMPLETE').exists():raise ValueError('Lloyd run incomplete')
    x=np.load(root/'local_cache/transformed.npy',mmap_mode='r')
    with np.load(args.archived_samples) as z:evaluation,pool=split_indices(len(x),70492,z['evaluation'])
    d=pd.read_csv(args.week1);d=d[(d['split']==0)&(d.scheme=='100k')&(d.k==3)].sort_values('replicate')
    lloyd_results=pd.read_csv(root/'run_results.csv').set_index(['replicate','optimizer_seed'])
    rows=[]
    with threadpool_limits(limits=3):
        _,ref_training,ref_holdout=scale_training(x,pool,evaluation)
        ref=MiniBatchKMeans(n_clusters=3,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(ref_training).predict(ref_holdout)
        del ref_training,ref_holdout
        for _,r in d.iterrows():
            rep=int(r.replicate);sample=np.random.default_rng(int(r.sample_seed)).choice(pool,100000,replace=False)
            if index_hash(sample)!=r.training_indices_sha256:raise ValueError('Matched subset mismatch')
            _,training,heldout=scale_training(x,sample,evaluation)
            mb=MiniBatchKMeans(n_clusters=3,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(training)
            labels=mb.predict(heldout)
            verified_ari=adjusted_rand_score(ref,labels)
            if abs(verified_ari-float(r.ari))>1e-12:raise ValueError('Recreated MiniBatch fit does not match Week 1 ARI')
            for seed in (492,493,494):
                lloyd=np.load(root/f'local_cache/pred_r{rep}_s{seed}.npz')['labels']
                rows.append(dict(replicate=rep,sample_seed=int(r.sample_seed),lloyd_seed=seed,
                                 ari_minibatch_vs_lloyd=adjusted_rand_score(labels,lloyd),
                                 minibatch_week1_ari=float(r.ari),verified_minibatch_ari=verified_ari,
                                 minibatch_inertia=float(mb.inertia_),
                                 lloyd_inertia=float(lloyd_results.loc[(rep,seed),'inertia']),
                                 lloyd_vs_minibatch_relative_inertia=(float(lloyd_results.loc[(rep,seed),'inertia'])-float(mb.inertia_))/float(mb.inertia_)))
            print(f'matched algorithms subset {rep}',flush=True)
    pd.DataFrame(rows).to_csv(root/'matched_algorithm_comparison.csv',index=False)


if __name__=='__main__':main()
