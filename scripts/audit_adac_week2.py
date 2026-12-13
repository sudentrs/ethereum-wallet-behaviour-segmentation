"""Recalculate Week 2 mixture scores from saved weights, means and covariances."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.special import logsumexp
from sklearn.cluster import MiniBatchKMeans
from threadpoolctl import threadpool_limits

try:
    from .audit_adac_week1 import pair_count_ari
    from .adac_week1_refit import write_json
    from .adac_leakage_free_refit import digest
except ImportError:
    from audit_adac_week1 import pair_count_ari
    from adac_week1_refit import write_json
    from adac_leakage_free_refit import digest

ROOT=Path(__file__).resolve().parents[1]

def direct_mixture_scores(x,weights,means,covariance,covariance_type):
    """Cholesky-density evaluation without GaussianMixture prediction/scoring."""
    n,d=x.shape;k=len(weights)
    components=np.empty((n,k),dtype=np.float64)
    for j in range(k):
        if covariance_type=='full':cov=covariance[j]
        elif covariance_type=='tied':cov=covariance
        elif covariance_type=='diag':cov=np.diag(covariance[j])
        elif covariance_type=='spherical':cov=np.eye(d)*covariance[j]
        else:raise ValueError('Unknown covariance type')
        chol=np.linalg.cholesky(cov)
        delta=solve_triangular(chol,(x-means[j]).T,lower=True,check_finite=True)
        components[:,j]=np.log(weights[j])-.5*(d*np.log(2*np.pi)+2*np.log(np.diag(chol)).sum()+(delta*delta).sum(axis=0))
    density=logsumexp(components,axis=1)
    return density,components.argmax(axis=1),np.exp(components-density[:,None]).sum(axis=0)

def run(directory):
    cache=directory/'local_cache'
    frame=pd.read_csv(directory/'gmm_fits.csv')
    input_audit=json.loads((directory/'input_audit.json').read_text())
    settings=json.loads((directory/'settings.json').read_text())
    assert digest(ROOT/'scripts/adac_week2_gmm.py')==settings['script_sha256']
    assert digest(ROOT/'docs/adac_week2/PROTOCOL.md')==settings['protocol_sha256']
    for name,path in input_audit['paths'].items():assert digest(ROOT/path)==input_audit['hashes'][name],name
    raw=np.load(ROOT/input_audit['paths']['matrix'],mmap_mode='r')
    archived=np.load(ROOT/input_audit['paths']['labels'],mmap_mode='r')
    kept=[i for i in range(16) if i!=13]
    samples=[np.random.default_rng(s).choice(len(raw),100000,replace=False) for s in [74110,74111,74112]]
    union=np.unique(np.concatenate(samples));available=np.setdiff1d(np.arange(len(raw)),union,assume_unique=True)
    evaluation=np.random.default_rng(84200).choice(available,20000,replace=False)
    np.testing.assert_array_equal(evaluation,np.load(cache/'evaluation_indices.npy'))
    np.testing.assert_array_equal(archived[evaluation],np.load(cache/'archived_evaluation_labels.npy'))
    scaler_error=0.
    for s,train in enumerate(samples):
        np.testing.assert_array_equal(train,np.load(cache/f'train_indices_s{s}.npy'))
        assert len(np.unique(train))==100000 and not np.intersect1d(train,evaluation).size
        original=np.array(raw[train][:,kept]);center=np.median(original,axis=0)
        q=np.percentile(original,[25,75],axis=0);scale=q[1]-q[0]
        # Match scikit-learn's documented near-constant scale guard.
        scale[scale<10*np.finfo(np.float64).eps]=1.
        saved=np.load(cache/f'scaler_s{s}.npz')
        scaler_error=max(scaler_error,float(np.abs(center-saved['center']).max()),float(np.abs(scale-saved['scale']).max()))
        np.testing.assert_allclose(center,saved['center'],rtol=0,atol=1e-14)
        np.testing.assert_allclose(scale,saved['scale'],rtol=0,atol=1e-14)
        np.testing.assert_allclose((original-center)/scale,np.load(cache/f'train_s{s}.npy'),rtol=1e-13,atol=1e-13)
        np.testing.assert_allclose((np.array(raw[evaluation][:,kept])-center)/scale,np.load(cache/f'evaluation_s{s}.npy'),rtol=1e-13,atol=1e-13)
        np.testing.assert_array_equal(archived[train],np.load(cache/f'archived_train_s{s}.npy'))
        z=np.load(cache/f'train_s{s}.npy',mmap_mode='r')
        ev=np.load(cache/f'evaluation_s{s}.npy',mmap_mode='r')
        km=MiniBatchKMeans(n_clusters=3,n_init=10,batch_size=8192,max_iter=200,random_state=492).fit(z)
        for which,data in [('train',z),('evaluation',ev)]:
            direct=np.square(data[:,None,:]-km.cluster_centers_[None,:,:]).sum(axis=2).argmin(axis=1)
            np.testing.assert_array_equal(direct,np.load(cache/f'sample_k3_{which}_s{s}.npy'))
            ref=archived[train] if which=='train' else archived[evaluation]
            assert abs(pair_count_ari(ref,direct)-input_audit['samples'][s][f'archived_vs_sample_k3_{which}_ari'])<1e-12
    max_density=max_bic=max_ari=max_effective=max_eigen=0.
    checked=[]
    components=pd.read_csv(directory/'component_diagnostics.csv')
    for r in frame.itertuples(index=False):
        if r.status!='ok':continue
        model=np.load(cache/f'{r.id}.npz');s=int(r.sample);d=model['means'].shape[1];k=int(r.k)
        dof=k*d+k-1
        if r.covariance=='full':dof+=k*d*(d+1)//2
        elif r.covariance=='tied':dof+=d*(d+1)//2
        elif r.covariance=='diag':dof+=k*d
        else:dof+=k
        assert dof==r.parameters
        saved_components=components[components.id==r.id].sort_values('component')
        assert len(saved_components)==k and np.isclose(model['weights'].sum(),1.)
        for which in ['train','evaluation']:
            z=np.load(cache/f'{which}_s{s}.npy',mmap_mode='r')
            density,labels,effective=direct_mixture_scores(z,model['weights'],model['means'],model['covariances'],r.covariance)
            density_error=float(np.abs(density-model[f'{which}_log_density']).max());max_density=max(max_density,density_error)
            np.testing.assert_allclose(density,model[f'{which}_log_density'],rtol=1e-8,atol=1e-6)
            np.testing.assert_array_equal(labels,model[f'{which}_labels'])
            for comp in ['archived_k3','sample_k3']:
                ref=np.load(cache/(('archived_evaluation_labels.npy' if which=='evaluation' else f'archived_train_s{s}.npy') if comp=='archived_k3' else f'sample_k3_{which}_s{s}.npy'))
                ari=pair_count_ari(ref,labels);error=abs(ari-getattr(r,f'ari_{comp}_{which}'));max_ari=max(max_ari,error)
                assert error<1e-12
            if which=='train':
                bic=-2*density.sum()+dof*np.log(len(z));max_bic=max(max_bic,abs(bic-r.bic))
                assert np.isclose(bic,r.bic,rtol=1e-9,atol=1e-3)
                eff_error=float(np.abs(effective-model['effective_counts']).max());max_effective=max(max_effective,eff_error)
                np.testing.assert_allclose(effective,model['effective_counts'],rtol=1e-7,atol=1e-4)
                np.testing.assert_array_equal(np.bincount(labels,minlength=k),saved_components.train_count)
            else:
                assert np.isclose(density.mean(),r.evaluation_mean_log_likelihood,rtol=1e-8,atol=1e-6)
                np.testing.assert_array_equal(np.bincount(labels,minlength=k),saved_components.evaluation_count)
        for j,c in enumerate(saved_components.itertuples(index=False)):
            cov=model['covariances']
            if r.covariance=='full':eigen=np.linalg.eigvalsh(cov[j])
            elif r.covariance=='tied':eigen=np.linalg.eigvalsh(cov)
            elif r.covariance=='diag':eigen=np.sort(cov[j])
            else:eigen=np.repeat(cov[j],d)
            max_eigen=max(max_eigen,abs(float(eigen[0])-c.min_eigenvalue))
            assert np.isclose(eigen[0],c.min_eigenvalue,rtol=1e-8,atol=1e-12)
            assert np.isclose(eigen[-1]/eigen[0],c.condition_number,rtol=1e-7)
            assert bool(eigen[0]<=1.05*r.reg_covar)==c.eigenvalue_near_regularization_floor
        checked.append(dict(id=r.id,max_density_error=density_error))
        if len(checked)%20==0:print(f'Audited {len(checked)} mixtures',flush=True)
    winners=json.loads((directory/'selected_models.json').read_text())
    for w in winners:
        group=frame[(frame.phase=='grid')&(frame['sample']==w['sample'])&(frame.reg_covar==w['reg_covar'])&(frame.status=='ok')]
        group=group[group.converged==True].sort_values(['bic','id'])
        assert w['selection_available']==(not group.empty)
        if not group.empty:assert w['id']==group.iloc[0].id
    assert len(frame[frame.phase=='grid'])==200
    assert len(checked)==sum(frame.status=='ok')
    report=dict(passed=True,checked_grid_fits=200,checked_successful_fits=len(checked),checked_scalers=3,
        all_training_evaluation_intersections_zero=True,sample_k3_comparators_reproduced=True,maximum_scaler_parameter_error=scaler_error,
        maximum_direct_log_density_error=max_density,maximum_recalculated_bic_error=max_bic,
        maximum_recalculated_ari_error=max_ari,maximum_effective_count_error=max_effective,
        maximum_min_eigenvalue_error=max_eigen,selection_recalculated=True,
        implementation='Direct Cholesky Gaussian densities, explicit parameter counts, integer-pair ARI, direct NumPy quantiles.',
        independent_external_statistical_review=False,verifier_sha256=digest(Path(__file__)))
    write_json(directory/'computational_audit.json',report)
    completion=json.loads((directory/'completion.json').read_text())
    completion['computational_audit_complete']=True
    completion['audited_successful_fits']=len(checked)
    write_json(directory/'completion.json',completion)
    print(json.dumps(report,indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--directory',type=Path,required=True)
    args=parser.parse_args()
    with threadpool_limits(limits=3):run(args.directory)

if __name__=='__main__':main()
