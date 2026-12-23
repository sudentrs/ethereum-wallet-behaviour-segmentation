"""Repeat Week 3 on exact bootstrap draws and half-splits with Lloyd K-means."""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import KMeans
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

from adac_leakage_free_refit import digest
from adac_stability_experiments import prediction_strength
from adac_week1_refit import index_hash


def fit(z,k):
    return KMeans(n_clusters=k,algorithm='lloyd',n_init=10,max_iter=300,random_state=492).fit(z)


def draws(n,rep):
    rng=np.random.default_rng(75000+rep)
    boot=rng.integers(0,n,size=n)
    train,test=np.array_split(rng.permutation(n),2)
    return boot,train,test


def atomic_csv(df,path):
    tmp=path.with_suffix('.pending');df.to_csv(tmp,index=False);tmp.replace(path)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matrix',type=Path,required=True)
    p.add_argument('--week3',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--samples',default='74110,74111,74112')
    p.add_argument('--ks',default='2,3,4,5,6')
    p.add_argument('--repeats',type=int,default=100)
    p.add_argument('--threads',type=int,default=3)
    p.add_argument('--resume',action='store_true')
    a=p.parse_args();samples=[int(v) for v in a.samples.split(',')];ks=[int(v) for v in a.ks.split(',')]
    meta=json.loads((a.week3/'settings.json').read_text(encoding='utf-8'))
    if digest(a.matrix)!=meta['matrix_sha256'] or sklearn.__version__!='1.8.0':raise ValueError('Matrix hash or scikit-learn version mismatch')
    if len(set(samples))!=len(samples) or len(set(ks))!=len(ks) or not set(samples)<=set([74110,74111,74112]) or not set(ks)<=set(range(2,7)) or not 1<=a.repeats<=100 or a.threads<1:raise ValueError('Invalid settings')
    config={'matrix_sha256':meta['matrix_sha256'],'week3_settings_sha256':digest(a.week3/'settings.json'),
            'samples':samples,'ks':ks,'repeats':a.repeats,'threads':a.threads,'sklearn':sklearn.__version__,
            'model':'KMeans algorithm=lloyd n_init=10 max_iter=300 random_state=492',
            'scaling':'independent robust scaler per sample, bootstrap and half; shared across k for identical rows',
            'draw_seed':'75000+replicate; bootstrap draw precedes half-split permutation'}
    if a.out.exists():
        if not a.resume or json.loads((a.out/'settings.json').read_text(encoding='utf-8'))!=config:raise ValueError('Output exists; resume requires identical settings')
    else:
        a.out.mkdir(parents=True);(a.out/'settings.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    x=np.load(a.matrix,mmap_mode='r');jpath=a.out/'jaccard.csv';ppath=a.out/'prediction_strength.csv'
    jrows=pd.read_csv(jpath).to_dict('records') if jpath.exists() else []
    prows=pd.read_csv(ppath).to_dict('records') if ppath.exists() else []
    completed={(int(r['sample_seed']),int(r['k']),int(r['replicate'])) for r in prows}
    # A prediction row is valid only when all associated cluster rows were saved.
    for seed,k,rep in completed:
        n=sum(int(r['sample_seed'])==seed and int(r['k'])==k and int(r['replicate'])==rep for r in jrows)
        if n!=k:raise ValueError('Incomplete checkpoint: prediction/Jaccard row mismatch')
    start=time.perf_counter()
    with threadpool_limits(limits=a.threads):
        for seed in samples:
            ix=np.random.default_rng(seed).choice(len(x),100000,replace=False)
            if index_hash(ix)!=meta['sample_index_hashes'][str(seed)]:raise ValueError('Sample hash mismatch')
            data=np.asarray(x[ix]);sc=RobustScaler().fit(data);scaled=sc.transform(data)
            refs={k:fit(scaled,k).labels_ for k in ks}
            sizes={k:np.bincount(refs[k],minlength=k) for k in ks}
            for rep in range(a.repeats):
                needed=[k for k in ks if (seed,k,rep) not in completed]
                if not needed:continue
                boot,train,test=draws(len(data),rep);unique=np.unique(boot)
                bs=RobustScaler().fit(data[boot]);ts=RobustScaler().fit(data[train]);vs=RobustScaler().fit(data[test])
                boot_z=bs.transform(data[boot]);unique_z=bs.transform(data[unique])
                train_z=ts.transform(data[train]);test_z=vs.transform(data[test])
                train_to_test=ts.transform(data[test]);test_to_train=vs.transform(data[train])
                for k in needed:
                    bm=fit(boot_z,k);assigned=bm.predict(unique_z)
                    counts=np.bincount(k*refs[k][unique]+assigned,minlength=k*k).reshape(k,k)
                    union=counts.sum(axis=1)[:,None]+counts.sum(axis=0)-counts
                    overlaps=np.divide(counts,union,out=np.zeros((k,k)),where=union>0)
                    for c in range(k):
                        jrows.append(dict(sample_seed=seed,k=k,replicate=rep,cluster=c,
                            reference_size=int(sizes[k][c]),unique_bootstrap_size=len(unique),
                            reference_members_observed=int(counts[c].sum()),
                            jaccard=float(overlaps[c].max()) if counts[c].sum() else np.nan))
                    tm=fit(train_z,k);vm=fit(test_z,k)
                    prows.append(dict(sample_seed=seed,k=k,replicate=rep,
                        forward=prediction_strength(vm.labels_,tm.predict(train_to_test),k),
                        reverse=prediction_strength(tm.labels_,vm.predict(test_to_train),k),
                        bootstrap_index_sha256=index_hash(boot),train_index_sha256=index_hash(train),
                        test_index_sha256=index_hash(test)))
                    completed.add((seed,k,rep))
                atomic_csv(pd.DataFrame(jrows),jpath);atomic_csv(pd.DataFrame(prows),ppath)
                print(f'sample={seed} repeat={rep+1}/{a.repeats} completed={len(completed)} elapsed={time.perf_counter()-start:.1f}s',flush=True)
    if len(completed)!=len(samples)*len(ks)*a.repeats:raise ValueError('Incomplete grid')
    (a.out/'COMPLETE').write_text('completed\n',encoding='utf-8')


if __name__=='__main__':main()
