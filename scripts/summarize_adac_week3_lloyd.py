"""Pair Week 3 MiniBatch/Lloyd scores; match references on common sample."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest
from adac_week1_refit import index_hash
from adac_week3_lloyd import draws, fit


def describe(a):
    a=np.asarray(a,dtype=float);a=a[np.isfinite(a)]
    if not len(a):return dict(n=0,mean=None,median=None,p05=None,p95=None,minimum=None,maximum=None)
    return dict(n=len(a),mean=float(a.mean()),median=float(np.median(a)),p05=float(np.quantile(a,.05)),
                p95=float(np.quantile(a,.95)),minimum=float(a.min()),maximum=float(a.max()))


def match_references(mini,full,k):
    counts=np.bincount(k*mini+full,minlength=k*k).reshape(k,k)
    rr,cc=linear_sum_assignment(-counts)
    return counts,rr,cc


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matrix',type=Path,required=True);p.add_argument('--week3',type=Path,required=True)
    p.add_argument('--lloyd',type=Path,required=True);a=p.parse_args()
    if not (a.lloyd/'COMPLETE').exists():raise ValueError('Lloyd run not complete')
    config=json.loads((a.lloyd/'settings.json').read_text(encoding='utf-8'))
    if digest(a.matrix)!=config['matrix_sha256']:raise ValueError('Matrix hash mismatch')
    data=np.load(a.matrix,mmap_mode='r');newj=pd.read_csv(a.lloyd/'jaccard.csv');newp=pd.read_csv(a.lloyd/'prediction_strength.csv')
    maps=[];summaries=[];jpair=[];ppair=[]
    expected=len(config['samples'])*len(config['ks'])*config['repeats']
    if len(newp)!=expected or newp.duplicated(['sample_seed','k','replicate']).any():raise ValueError('Incomplete/duplicate predictions')
    with threadpool_limits(limits=config['threads']):
        for seed in config['samples']:
            indices=np.random.default_rng(seed).choice(len(data),100000,replace=False)
            week3settings=json.loads((a.week3/'settings.json').read_text(encoding='utf-8'))
            if index_hash(indices)!=week3settings['sample_index_hashes'][str(seed)]:raise ValueError('Sample mismatch')
            x=np.asarray(data[indices]);z=RobustScaler().fit_transform(x)
            oldj=pd.read_csv(a.week3/f'jaccard_{seed}.csv');oldp=pd.read_csv(a.week3/f'prediction_strength_{seed}.csv')
            for k in config['ks']:
                mini=MiniBatchKMeans(n_clusters=k,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(z)
                full=fit(z,k);counts,rr,cc=match_references(mini.labels_,full.labels_,k)
                orig=oldj[(oldj.k==k)&(oldj.replicate==0)].sort_values('cluster')
                if not np.array_equal(np.bincount(mini.labels_,minlength=k),orig.reference_size.to_numpy()):raise ValueError('Reference sizes mismatch')
                for rep in range(config['repeats']):
                    boot,train,test=draws(len(x),rep)
                    chk=newp[(newp.sample_seed==seed)&(newp.k==k)&(newp.replicate==rep)].iloc[0]
                    if (index_hash(boot),index_hash(train),index_hash(test))!=(chk.bootstrap_index_sha256,chk.train_index_sha256,chk.test_index_sha256):raise ValueError('Draw reconstruction mismatch')
                for r,c in zip(rr,cc):
                    maps.append(dict(sample_seed=seed,k=k,minibatch_cluster=int(r),lloyd_cluster=int(c),
                        mini_reference_size=int(counts[r].sum()),lloyd_reference_size=int(counts[:,c].sum()),
                        reference_overlap=int(counts[r,c]),reference_ari=adjusted_rand_score(mini.labels_,full.labels_)))
                    oj=oldj[(oldj.k==k)&(oldj.cluster==r)][['replicate','jaccard']]
                    nj=newj[(newj.sample_seed==seed)&(newj.k==k)&(newj.cluster==c)][['replicate','jaccard']]
                    paired=oj.merge(nj,on='replicate',suffixes=('_minibatch','_lloyd'),validate='one_to_one')
                    if len(paired)!=config['repeats']:raise ValueError('Jaccard pair count mismatch')
                    for _,q in paired.iterrows():jpair.append(dict(sample_seed=seed,k=k,minibatch_cluster=int(r),lloyd_cluster=int(c),replicate=int(q.replicate),minibatch_jaccard=q.jaccard_minibatch,lloyd_jaccard=q.jaccard_lloyd,difference=q.jaccard_lloyd-q.jaccard_minibatch))
                op=oldp[oldp.k==k][['replicate','forward','reverse']]
                npart=newp[(newp.sample_seed==seed)&(newp.k==k)][['replicate','forward','reverse']]
                pair=op.merge(npart,on='replicate',suffixes=('_minibatch','_lloyd'),validate='one_to_one')
                if len(pair)!=config['repeats']:raise ValueError('Prediction pair count mismatch')
                for _,q in pair.iterrows():
                    om=(q.forward_minibatch+q.reverse_minibatch)/2;nm=(q.forward_lloyd+q.reverse_lloyd)/2
                    ppair.append(dict(sample_seed=seed,k=k,replicate=int(q.replicate),minibatch_forward=q.forward_minibatch,minibatch_reverse=q.reverse_minibatch,lloyd_forward=q.forward_lloyd,lloyd_reverse=q.reverse_lloyd,minibatch_paired=om,lloyd_paired=nm,difference=nm-om))
                summaries.append(dict(sample_seed=seed,k=k,metric='prediction_strength',**describe((pair.forward_lloyd+pair.reverse_lloyd)/2)))
                print(f'summarized sample={seed} K={k}',flush=True)
    maps=pd.DataFrame(maps);jpair=pd.DataFrame(jpair);ppair=pd.DataFrame(ppair)
    for (seed,k,m,l),g in jpair.groupby(['sample_seed','k','minibatch_cluster','lloyd_cluster']):
        for col,metric in [('minibatch_jaccard','jaccard_minibatch'),('lloyd_jaccard','jaccard_lloyd'),('difference','jaccard_paired_difference')]:
            summaries.append(dict(sample_seed=int(seed),k=int(k),minibatch_cluster=int(m),lloyd_cluster=int(l),metric=metric,**describe(g[col])))
    for (seed,k),g in ppair.groupby(['sample_seed','k']):
        for col,metric in [('minibatch_paired','prediction_minibatch'),('difference','prediction_paired_difference')]:
            summaries.append(dict(sample_seed=int(seed),k=int(k),metric=metric,**describe(g[col])))
    maps.to_csv(a.lloyd/'reference_matches.csv',index=False)
    jpair.to_csv(a.lloyd/'paired_jaccard.csv',index=False)
    ppair.to_csv(a.lloyd/'paired_prediction_strength.csv',index=False)
    pd.DataFrame(summaries).to_csv(a.lloyd/'paired_summary.csv',index=False)
    (a.lloyd/'summary_COMPLETE').write_text('completed\n',encoding='utf-8')


if __name__=='__main__':main()
