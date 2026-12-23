"""Reconstruct draws and independently recompute selected Week 3 scores."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest
from adac_week1_refit import index_hash
from adac_week3_lloyd import draws


def score(reference,predicted,k):
    scores=[]
    for c in range(k):
        cluster=set(np.flatnonzero(reference==c))
        candidates=[set(np.flatnonzero(predicted==d)) for d in range(k)]
        scores.append(max(len(cluster & other)/len(cluster | other) if cluster | other else 0 for other in candidates) if cluster else np.nan)
    return np.array(scores)


def strength(truth,predicted,k):
    scores=[]
    for c in range(k):
        vals=predicted[truth==c];n=len(vals)
        if n<2:return np.nan
        _,freq=np.unique(vals,return_counts=True)
        scores.append(sum(int(q)*(int(q)-1) for q in freq)/(n*(n-1)))
    return min(scores)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--matrix',type=Path,required=True)
    p.add_argument('--week3',type=Path,required=True);p.add_argument('--lloyd',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    config=json.loads((a.lloyd/'settings.json').read_text());meta=json.loads((a.week3/'settings.json').read_text())
    if not (a.lloyd/'COMPLETE').exists() or digest(a.matrix)!=config['matrix_sha256']:raise ValueError('Missing completion or matrix mismatch')
    x=np.load(a.matrix,mmap_mode='r');nj=pd.read_csv(a.lloyd/'jaccard.csv');npred=pd.read_csv(a.lloyd/'prediction_strength.csv');records=[]
    with threadpool_limits(limits=3):
        for seed in config['samples']:
            ids=np.random.default_rng(seed).choice(len(x),100000,replace=False)
            if index_hash(ids)!=meta['sample_index_hashes'][str(seed)]:raise ValueError('Sample mismatch')
            data=np.asarray(x[ids]);z=RobustScaler().fit_transform(data)
            oldj=pd.read_csv(a.week3/f'jaccard_{seed}.csv');oldp=pd.read_csv(a.week3/f'prediction_strength_{seed}.csv')
            boot,train,test=draws(len(data),0);unique=np.unique(boot)
            bs=RobustScaler().fit(data[boot]);ts=RobustScaler().fit(data[train]);vs=RobustScaler().fit(data[test])
            for k in [2,3,6]:
                for name,make in [('minibatch',lambda:MiniBatchKMeans(n_clusters=k,n_init=10,batch_size=8192,max_iter=200,random_state=492)),
                                  ('lloyd',lambda:KMeans(n_clusters=k,n_init=10,max_iter=300,algorithm='lloyd',random_state=492))]:
                    ref=make().fit(z);b=make().fit(bs.transform(data[boot]))
                    t=make().fit(ts.transform(data[train]));v=make().fit(vs.transform(data[test]))
                    actual_j=score(ref.labels_[unique],b.predict(bs.transform(data[unique])),k)
                    actual_f=strength(v.labels_,t.predict(ts.transform(data[test])),k)
                    actual_r=strength(t.labels_,v.predict(vs.transform(data[train])),k)
                    if name=='minibatch':
                        expected_j=oldj[(oldj.k==k)&(oldj.replicate==0)].sort_values('cluster').jaccard.to_numpy()
                        expected_p=oldp[(oldp.k==k)&(oldp.replicate==0)].iloc[0]
                    else:
                        expected_j=nj[(nj.sample_seed==seed)&(nj.k==k)&(nj.replicate==0)].sort_values('cluster').jaccard.to_numpy()
                        expected_p=npred[(npred.sample_seed==seed)&(npred.k==k)&(npred.replicate==0)].iloc[0]
                    errors=[float(np.nanmax(np.abs(actual_j-expected_j))),abs(float(actual_f)-float(expected_p.forward)),abs(float(actual_r)-float(expected_p.reverse))]
                    records.append(dict(sample_seed=seed,k=k,algorithm=name,max_jaccard_error=errors[0],forward_error=errors[1],reverse_error=errors[2],
                        reference_iterations=int(ref.n_iter_),bootstrap_iterations=int(b.n_iter_),
                        train_iterations=int(t.n_iter_),test_iterations=int(v.n_iter_),
                        iteration_cap=int(ref.max_iter)))
                    if max(errors)>1e-12:raise ValueError(f'Score mismatch {seed}/{k}/{name}: {errors}')
                    print(f'audited {seed} K{k} {name}',flush=True)
    a.output.write_text(json.dumps({'passed':True,'audited':records,'method':'recomputed replicate 0 scores via explicit set intersections and pair counts; not external review'},indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
