"""Restartable Week 2 GMM grid, diagnostics, and same-cohort held-out scores."""
from __future__ import annotations
import argparse
import json
import platform
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import RobustScaler
from threadpoolctl import threadpool_limits

try:
    from .adac_week1_refit import FEATURES, FEATURE_SHA, COHORT_SHA, validate_indices, index_hash, write_json, write_csv
    from .adac_leakage_free_refit import digest
except ImportError:
    from adac_week1_refit import FEATURES, FEATURE_SHA, COHORT_SHA, validate_indices, index_hash, write_json, write_csv
    from adac_leakage_free_refit import digest

ROOT=Path(__file__).resolve().parents[1]
DROP='in_out_day_balance'
COVARIANCES=('spherical','diag','tied','full')
REGULARIZATIONS=(1e-6,1e-5,1e-4)
SAMPLE_SEEDS=(74110,74111,74112)
LABEL_SHA='efb7359b926ceaa3497a2aa16c318b95919c22d7592a4e5649493dc472e633e4'

def parameter_count(k,d,cov):
    covariance={'spherical':k,'diag':k*d,'tied':d*(d+1)//2,'full':k*d*(d+1)//2}[cov]
    return (k-1)+k*d+covariance

def covariance_matrices(covariance,cov,k,d):
    if cov=='full': return np.asarray(covariance)
    if cov=='tied': return np.repeat(np.asarray(covariance)[None],k,axis=0)
    if cov=='diag': return np.array([np.diag(v) for v in covariance])
    return np.array([np.eye(d)*v for v in covariance])

def make_indices(n,size=100000,evaluation_size=20000):
    samples=[np.random.default_rng(seed).choice(n,size,replace=False) for seed in SAMPLE_SEEDS]
    available=np.ones(n,dtype=bool)
    for sample in samples: available[sample]=False
    evaluation=np.random.default_rng(84200).choice(np.flatnonzero(available),evaluation_size,replace=False)
    for sample in samples: validate_indices(sample,evaluation,n)
    return samples,evaluation

def choose_winners(rows):
    frame=pd.DataFrame(rows)
    good=frame[(frame.phase=='grid') & (frame.status=='ok') & frame.bic.notna()]
    output=[]
    for (sample,reg),group in good.groupby(['sample','reg_covar'],sort=True):
        finite=group[np.isfinite(group.bic)]
        converged=finite[finite.converged==True]
        any_best=finite.sort_values(['bic','id']).iloc[0]
        if converged.empty:
            output.append(dict(sample=int(sample),reg_covar=float(reg),selection_available=False,finite_minimum_id=any_best.id))
            continue
        best=converged.sort_values(['bic','id']).iloc[0]
        second=converged.sort_values(['bic','id']).iloc[1] if len(converged)>1 else None
        output.append(dict(best.to_dict(),selection_available=True,finite_minimum_id=any_best.id,
                           finite_minimum_converged=bool(any_best.converged),
                           delta_bic_runner_up=float(second.bic-best.bic) if second is not None else None,
                           k_at_upper_boundary=bool(best.k==10)))
    return output

def prepare(args):
    source=ROOT/'results/adac/week1_leakage_free_20261212'
    audit=json.loads((source/'input_audit.json').read_text())
    settings=json.loads((source/'settings.json').read_text())
    paths={'features':ROOT/'data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv',
           'cohort':ROOT/'results/year_end_2022_full_cohort/cohort_members.csv.gz',
           'matrix':source/'local_cache/transformed_features.npy',
           'labels':ROOT/'data/interim/year_end_2022_count_cohort/annual_fits_reproduced/k3_seed492_labels.npy',
           'annual_manifest':ROOT/'results/year_end_2022_count_cohort/annual/annual_artifact_manifest.json'}
    hashes={name:digest(path) for name,path in paths.items()}
    if hashes['features']!=FEATURE_SHA or hashes['cohort']!=COHORT_SHA or hashes['matrix']!=audit['matrix_sha256']:
        raise ValueError('Verified input hashes differ')
    if settings['features_sha256']!=FEATURE_SHA or settings['cohort_sha256']!=COHORT_SHA or audit['features']!=FEATURES or not audit['membership_equal']:
        raise ValueError('Week 1 schema/provenance mismatch')
    manifest=json.loads(paths['annual_manifest'].read_text())
    archived=next(r for r in manifest['runs'] if r['k']==3 and r['seed']==492)
    if hashes['labels']!=LABEL_SHA or archived['labels_sha256']!=LABEL_SHA or manifest['wallet_source_sha256']!=FEATURE_SHA or manifest['feature_columns']!=FEATURES:
        raise ValueError('Archived K3 label alignment is not verified')
    x=np.load(paths['matrix'],mmap_mode='r');labels=np.load(paths['labels'],mmap_mode='r')
    if x.shape!=(2508997,16) or labels.shape!=(len(x),): raise ValueError('Unexpected matrix/label shape')
    cache=args.out/'local_cache'; cache.mkdir(exist_ok=True)
    samples,evaluation=make_indices(len(x))
    keep=[i for i,c in enumerate(FEATURES) if c!=DROP]
    np.save(cache/'evaluation_indices.npy',evaluation)
    np.save(cache/'archived_evaluation_labels.npy',labels[evaluation])
    sample_audits=[]
    for s,train in enumerate(samples):
        raw=np.array(x[train],dtype=np.float64)
        residual=raw[:,FEATURES.index('in_active_day_ratio')]-raw[:,FEATURES.index('out_active_day_ratio')]-raw[:,FEATURES.index(DROP)]
        scaler=RobustScaler().fit(raw[:,keep])
        z=scaler.transform(raw[:,keep]);ev=scaler.transform(np.array(x[evaluation][:,keep]))
        np.save(cache/f'train_s{s}.npy',z);np.save(cache/f'evaluation_s{s}.npy',ev)
        np.save(cache/f'train_indices_s{s}.npy',train)
        np.save(cache/f'archived_train_s{s}.npy',labels[train])
        np.savez(cache/f'scaler_s{s}.npz',center=scaler.center_,scale=scaler.scale_)
        km=MiniBatchKMeans(n_clusters=3,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(z)
        np.save(cache/f'sample_k3_train_s{s}.npy',km.predict(z));np.save(cache/f'sample_k3_evaluation_s{s}.npy',km.predict(ev))
        sample_audits.append(dict(sample=s,sample_seed=SAMPLE_SEEDS[s],train_size=len(train),evaluation_size=len(evaluation),
            train_hash=index_hash(train),evaluation_hash=index_hash(evaluation),overlap=0,
            rank_16=int(np.linalg.matrix_rank(raw)),rank_15=int(np.linalg.matrix_rank(raw[:,keep])),
            relation_max_abs_residual=float(np.abs(residual).max()),
            scaler_center=scaler.center_.tolist(),scaler_scale=scaler.scale_.tolist(),
            archived_vs_sample_k3_train_ari=float(adjusted_rand_score(labels[train],km.predict(z))),
            archived_vs_sample_k3_evaluation_ari=float(adjusted_rand_score(labels[evaluation],km.predict(ev)))))
    write_json(args.out/'input_audit.json',dict(paths={k:str(v.relative_to(ROOT)) for k,v in paths.items()},hashes=hashes,
        feature_order_wallet_sha256=audit['feature_order_wallet_sha256'],features=[FEATURES[i] for i in keep],dropped_feature=DROP,
        samples=sample_audits,training_sample_pairwise_overlap=[dict(a=i,b=j,addresses=int(np.intersect1d(samples[i],samples[j]).size)) for i in range(3) for j in range(i+1,3)],
        common_evaluation_excludes_all_training_samples=True))

def fit_one(out,sample,k,cov,reg,seed=492,phase='grid'):
    ident=f'{phase}_s{sample}_r{reg:g}_k{k}_{cov}_seed{seed}'
    result_path=out/'local_cache'/f'{ident}.json'
    if result_path.exists(): return json.loads(result_path.read_text())
    cache=out/'local_cache';z=np.load(cache/f'train_s{sample}.npy',mmap_mode='r');ev=np.load(cache/f'evaluation_s{sample}.npy',mmap_mode='r')
    row=dict(id=ident,phase=phase,sample=sample,sample_seed=SAMPLE_SEEDS[sample],k=k,covariance=cov,reg_covar=reg,optimizer_seed=seed,n_init=5,train_size=len(z),evaluation_size=len(ev))
    start=time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            m=GaussianMixture(n_components=k,covariance_type=cov,n_init=5,max_iter=300,tol=1e-3,random_state=seed,reg_covar=reg).fit(z)
        resp=m.predict_proba(z);train_labels=resp.argmax(axis=1);test_labels=m.predict(ev)
        train_ll=m.score_samples(z);test_ll=m.score_samples(ev)
        params=parameter_count(k,z.shape[1],cov)
        bic=float(-2*train_ll.sum()+params*np.log(len(z)))
        returned_bic=float(m.bic(z))
        if not np.isclose(bic,returned_bic,rtol=1e-12,atol=1e-6): raise RuntimeError('BIC parameter count mismatch')
        mats=covariance_matrices(m.covariances_,cov,k,z.shape[1]);eigen=np.linalg.eigvalsh(mats)
        effective=resp.sum(axis=0);hard=np.bincount(train_labels,minlength=k);held=np.bincount(test_labels,minlength=k)
        condition=eigen[:,-1]/eigen[:,0]
        components=[]
        for j in range(k): components.append(dict(id=ident,component=j,weight=float(m.weights_[j]),effective_count=float(effective[j]),train_count=int(hard[j]),evaluation_count=int(held[j]),
            min_eigenvalue=float(eigen[j,0]),max_eigenvalue=float(eigen[j,-1]),condition_number=float(condition[j]),
            eigenvalue_near_regularization_floor=bool(eigen[j,0]<=1.05*reg),hard_empty=bool(hard[j]==0),effective_below_20=bool(effective[j]<20),condition_above_1e8=bool(condition[j]>1e8)))
        row.update(status='ok',bic=bic,sklearn_bic=returned_bic,parameters=params,train_log_likelihood_sum=float(train_ll.sum()),evaluation_mean_log_likelihood=float(test_ll.mean()),
            evaluation_log_likelihood_se=float(test_ll.std(ddof=1)/np.sqrt(len(ev))),converged=bool(m.converged_),iterations=int(m.n_iter_),
            minimum_weight=float(m.weights_.min()),minimum_effective_count=float(effective.min()),minimum_hard_count=int(hard.min()),
            minimum_eigenvalue=float(eigen[:,0].min()),maximum_condition_number=float(condition.max()),
            components_at_regularization_floor=sum(c['eigenvalue_near_regularization_floor'] for c in components),
            hard_empty_components=sum(c['hard_empty'] for c in components),warnings=' | '.join(str(w.message) for w in caught))
        for name,which in [('archived_k3','archived'),('sample_k3','sample_k3')]:
            train_ref=np.load(cache/(f'archived_train_s{sample}.npy' if which=='archived' else f'sample_k3_train_s{sample}.npy'))
            ev_ref=np.load(cache/('archived_evaluation_labels.npy' if which=='archived' else f'sample_k3_evaluation_s{sample}.npy'))
            row[f'ari_{name}_train']=float(adjusted_rand_score(train_ref,train_labels))
            row[f'ari_{name}_evaluation']=float(adjusted_rand_score(ev_ref,test_labels))
        np.savez_compressed(cache/f'{ident}.npz',weights=m.weights_,means=m.means_,covariances=m.covariances_,train_labels=train_labels.astype(np.int16),evaluation_labels=test_labels.astype(np.int16),
                            train_log_density=train_ll,evaluation_log_density=test_ll,effective_counts=effective)
        write_json(cache/f'{ident}_components.json',components)
    except (ValueError,np.linalg.LinAlgError) as exc:
        row.update(status='failed',error=f'{type(exc).__name__}: {exc}')
    row['elapsed_seconds']=time.perf_counter()-start
    write_json(result_path,row)
    print(f"{ident}: {row['status']} BIC={row.get('bic',float('nan')):.1f} ({row['elapsed_seconds']:.1f}s)",flush=True)
    return row

def export(out,rows):
    write_csv(out/'gmm_fits.csv',rows)
    components=[]
    for r in rows:
        p=out/'local_cache'/f"{r['id']}_components.json"
        if p.exists(): components.extend(json.loads(p.read_text()))
    write_csv(out/'component_diagnostics.csv',components)
    winners=choose_winners(rows);write_json(out/'selected_models.json',winners)
    return winners

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--resume',action='store_true')
    p.add_argument('--prepare-only',action='store_true')
    args=p.parse_args()
    if sklearn.__version__!='1.8.0': raise RuntimeError('Use recorded scikit-learn 1.8.0 environment')
    config=dict(protocol_sha256=digest(ROOT/'docs/adac_week2/PROTOCOL.md'),script_sha256=digest(Path(__file__)),
        ks=list(range(1,11)),covariances=list(COVARIANCES),primary_regularizations=list(REGULARIZATIONS),sample_seeds=list(SAMPLE_SEEDS),
        secondary_regularization=1e-5,n_init=5,max_iter=300,tol=1e-3,optimizer_seed=492,additional_optimizer_seeds=[493,494],
        threads=3,python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__)
    if args.out.exists():
        if not args.resume: raise FileExistsError('Use a fresh directory or --resume')
        if json.loads((args.out/'settings.json').read_text())!=config: raise ValueError('Resume source/design/environment mismatch')
    else:
        args.out.mkdir(parents=True);write_json(args.out/'settings.json',config)
    with threadpool_limits(limits=3):
        if not (args.out/'input_audit.json').exists(): prepare(args)
        if args.prepare_only:return
        rows=[]
        for sample in range(3):
            for reg in (REGULARIZATIONS if sample==0 else [1e-5]):
                for k in range(1,11):
                    for cov in COVARIANCES:
                        rows.append(fit_one(args.out,sample,k,cov,reg));export(args.out,rows)
        winners=choose_winners(rows)
        for w in winners:
            if w['sample']==0 and w['selection_available']:
                for seed in [493,494]:rows.append(fit_one(args.out,0,int(w['k']),w['covariance'],w['reg_covar'],seed,'initialization_check'))
        export(args.out,rows)
    write_json(args.out/'completion.json',dict(grid_fits=sum(r['phase']=='grid' for r in rows),conditional_initialization_fits=sum(r['phase']!='grid' for r in rows),
        successful=sum(r['status']=='ok' for r in rows),failed=sum(r['status']=='failed' for r in rows),converged=sum(r.get('converged',False) for r in rows),
        fitting_complete=True,computational_audit_complete=False,independent_external_review=False))
    (args.out/'COMPLETE').write_text('Fitting complete; audit and interpretation are separate.\n')

if __name__=='__main__':main()
