"""Separate computational checks of Week 1 artifacts; not an external statistical review."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def rows_hash(a):
    return hashlib.sha256(np.asarray(a, dtype='<i8').tobytes()).hexdigest()


def pair_count_ari(first, second):
    """Compute ARI from integer pair counts without sklearn.metrics."""
    first, second = np.asarray(first), np.asarray(second)
    if first.shape != second.shape or first.ndim != 1:
        raise ValueError('Mismatched label vectors')
    n = len(first)
    if n < 2:
        return 1.0
    _, a = np.unique(first, return_inverse=True)
    _, b = np.unique(second, return_inverse=True)
    table = np.zeros((int(a.max())+1, int(b.max())+1), dtype=np.int64)
    np.add.at(table, (a, b), 1)
    pairs = sum(math.comb(int(v), 2) for v in table.flat)
    row_pairs = sum(math.comb(int(v), 2) for v in table.sum(axis=1))
    col_pairs = sum(math.comb(int(v), 2) for v in table.sum(axis=0))
    total = math.comb(n, 2)
    # Integer numerator/denominator avoid rounding the chance term first.
    numerator = 2*(pairs*total-row_pairs*col_pairs)
    denominator = (row_pairs+col_pairs)*total-2*row_pairs*col_pairs
    return 1.0 if denominator == 0 else numerator/denominator


def audit(directory, archived, pinned):
    settings = json.loads((directory/'settings.json').read_text())
    completion = json.loads((directory/'completion.json').read_text())
    if not completion['complete'] or not (directory/'COMPLETE').exists():
        raise ValueError('The experiment has not completed')
    for name, expected in completion['outputs'].items():
        if file_hash(directory/name) != expected:
            raise ValueError('Output hash mismatch: '+name)
    if file_hash(Path('scripts/adac_week1_refit.py')) != settings['script_sha256']:
        raise ValueError('Producer source changed after fitting')
    result = pd.read_csv(directory/'subset_refit_ari.csv')
    scalers = pd.read_csv(directory/'scaler_audit.csv')
    refs = pd.read_csv(directory/'reference_diagnostics.csv')
    summaries = pd.read_csv(directory/'ari_summary.csv')
    if len(result)!=450 or result.duplicated(['split','scheme','replicate','k']).any() or len(refs)!=15:
        raise ValueError('Missing or duplicate fits')
    cache = directory/'local_cache'
    x = np.load(cache/'transformed_features.npy', mmap_mode='r')
    input_audit=json.loads((directory/'input_audit.json').read_text())
    if file_hash(cache/'transformed_features.npy')!=input_audit['matrix_sha256']:
        raise ValueError('Input cache changed')
    previous=np.load(archived)['evaluation']
    max_ari_error=0.0
    scaler_sets=0
    max_center_error=max_scale_error=0.0
    selection_checks=[]
    for split,seed in enumerate(settings['split_seeds']):
        order=np.random.default_rng(seed).permutation(len(x))
        evaluation,pool=order[:50000],order[50000:]
        saved=np.load(cache/f'split_{split}.npz')
        np.testing.assert_array_equal(saved['evaluation'],evaluation)
        np.testing.assert_array_equal(saved['pool'],pool)
        if split==0: np.testing.assert_array_equal(evaluation,previous)
        reference=np.load(cache/f'reference_predictions_{split}.npz')
        for (scheme,rep), group in scalers[scalers.split==split].groupby(['scheme','replicate']):
            sample_seed=int(group.sample_seed.iloc[0])
            if scheme=='reference':
                train=pool
            else:
                choices=np.sort(pool) if scheme=='80pct' else pool
                size=int(.8*len(pool)) if scheme=='80pct' else 100000
                train=np.random.default_rng(sample_seed).choice(choices,size,replace=False)
            assert len(train)==int(group.training_size.iloc[0])
            assert np.intersect1d(train,evaluation).size==0
            assert len(np.unique(train))==len(train)
            assert (group.training_indices_sha256==rows_hash(train)).all()
            assert (group.evaluation_indices_sha256==rows_hash(evaluation)).all()
            # Independently compute exact marginal quantiles, one column at a time.
            for j,name in enumerate(input_audit['features']):
                q25,center,q75=np.quantile(x[train,j],[.25,.5,.75])
                scale=q75-q25
                if scale<10*np.finfo(np.float64).eps: scale=1.0
                record=group[group.feature==name].iloc[0]
                ce=abs(center-float(record.center));se=abs(scale-float(record.scale))
                max_center_error=max(max_center_error,ce);max_scale_error=max(max_scale_error,se)
                assert np.isclose(center,record.center,rtol=0,atol=1e-12),(split,scheme,rep,name,'center')
                assert np.isclose(scale,record.scale,rtol=0,atol=1e-12),(split,scheme,rep,name,'scale')
            scaler_sets+=1
            if scheme=='reference':
                rg=refs[refs.split==split]
                assert len(rg)==5 and (rg.training_indices_sha256==rows_hash(train)).all()
                continue
            fitrows=result[(result.split==split)&(result.scheme==scheme)&(result.replicate==int(rep))]
            assert len(fitrows)==5
            for record in fitrows.itertuples():
                assert record.training_indices_sha256==rows_hash(train)
                assert record.evaluation_indices_sha256==rows_hash(evaluation)
                predicted=np.load(cache/f'predictions_s{split}_{scheme}_r{int(rep)}_k{record.k}.npy')
                assert len(predicted)==len(evaluation)
                independent=pair_count_ari(reference[f'k{record.k}'],predicted)
                err=abs(independent-record.ari);max_ari_error=max(max_ari_error,err)
                assert err<1e-12,(split,scheme,rep,record.k,err)
                counts=np.bincount(predicted,minlength=record.k)
                assert counts.tolist()==json.loads(record.evaluation_cluster_sizes)
            selection_checks.append(dict(split=split,scheme=scheme,replicate=int(rep),
                training_size=len(train),training_indices_sha256=rows_hash(train),
                evaluation_indices_sha256=rows_hash(evaluation),overlap=0))
            if scaler_sets%10==0: print(f'audited {scaler_sets}/93 scaler sets',flush=True)
    assert scaler_sets==93
    for row in summaries.itertuples():
        values=result[(result.split==row.split)&(result.scheme==row.scheme)&(result.k==row.k)].ari.to_numpy()
        assert len(values)==row.replicates
        expected=[values.mean(),values.std(ddof=1),values.min(),np.quantile(values,.05),
                  np.median(values),np.quantile(values,.95),values.max()]
        actual=[row.mean,row.std,row.minimum,row.p05,row.median,row.p95,row.maximum]
        np.testing.assert_allclose(expected,actual,rtol=0,atol=1e-12)
    earlier=pd.read_csv(pinned)
    current=result[(result.split==0)&(result.scheme=='100k')&(result.replicate<20)]
    matching=current.merge(earlier,on=['k','replicate','sample_seed'],suffixes=('_new','_pinned'),validate='one_to_one')
    assert len(matching)==100
    maximum_pinned_difference=float(np.abs(matching.ari_new-matching.ari_pinned).max())
    pd.DataFrame(selection_checks).to_csv(directory/'reconstructed_sample_audit.csv',index=False)
    report=dict(passed=True,checked_subset_fits=450,checked_reference_fits=15,
        checked_scaler_training_sets=scaler_sets,primary_holdout_exact_match=True,
        all_reconstructed_training_evaluation_intersections_zero=True,
        scaler_parameters_recomputed_without_RobustScaler=True,
        maximum_scaler_center_error=max_center_error,maximum_scaler_scale_error=max_scale_error,
        ari_recomputed_from_integer_pair_counts=True,maximum_ari_recalculation_error=max_ari_error,
        summary_tables_recalculated=True,pinned_matching_rows=100,
        maximum_pinned_ari_difference=maximum_pinned_difference,
        pinned_values_equal_within_1e_minus12=maximum_pinned_difference<1e-12,
        independent_external_statistical_review=False,
        interpretation='Separate computational audit by the same assistant; not an independent external review.',
        verifier_sha256=file_hash(Path(__file__)))
    (directory/'computational_audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--archived',type=Path,default=Path('results/year_end_2022_count_cohort/referee_extension/annual_samples.npz'))
    p.add_argument('--pinned',type=Path,default=Path('results/adac/refit_pinned/subset_refit_ari.csv'))
    args=p.parse_args()
    audit(args.directory,args.archived,args.pinned)
