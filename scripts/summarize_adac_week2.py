"""Generate Week 2 evidence tables, figures and English interpretation."""
from __future__ import annotations
import argparse
import itertools
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import adjusted_rand_score

try:
    from .adac_week1_refit import FEATURES,write_json
    from .adac_leakage_free_refit import digest
except ImportError:
    from adac_week1_refit import FEATURES,write_json
    from adac_leakage_free_refit import digest

ROOT=Path(__file__).resolve().parents[1]
COVS=['spherical','diag','tied','full']
def md(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])

def affine_support(values):
    score=values[:,10]+values[:,11]-values[:,12]
    one=np.isclose(score,1,rtol=0,atol=1e-12);zero=np.isclose(score,0,rtol=0,atol=1e-12)
    return dict(rows=len(values),on_direction_plane=int(one.sum()),direction_score_zero=int(zero.sum()),
                outside_zero_and_one=int((~(one|zero)).sum()),fraction_on_direction_plane=float(one.mean()))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True)
    args=p.parse_args();out=args.directory;cache=out/'local_cache';docs=ROOT/'docs/adac_week2'
    frame=pd.read_csv(out/'gmm_fits.csv');grid=frame[frame.phase=='grid']
    audit=json.loads((out/'computational_audit.json').read_text());assert audit['passed']
    tests_record=json.loads((out/'tests_record.json').read_text());assert tests_record['passed']
    winners=pd.DataFrame(json.loads((out/'selected_models.json').read_text()))
    assert winners.selection_available.all()
    winners.to_csv(out/'selected_models.csv',index=False)
    fixed_k3=grid[(grid['sample']==0)&(grid.k==3)]
    fixed_k3.to_csv(out/'fixed_k3_comparison.csv',index=False)
    matrices=[]
    for (sample,reg),group in grid.groupby(['sample','reg_covar'],sort=True):
        pivot=group.pivot(index='k',columns='covariance',values='bic')[COVS]
        filename=f'bic_matrix_s{sample}_reg{reg:g}.csv';pivot.to_csv(out/filename);matrices.append(filename)
    component=pd.read_csv(out/'component_diagnostics.csv')
    selected=component[component.id.isin(winners.id)];selected.to_csv(out/'selected_component_diagnostics.csv',index=False)
    input_audit=json.loads((out/'input_audit.json').read_text())
    raw=np.load(ROOT/input_audit['paths']['matrix'],mmap_mode='r')
    affine_audit={'formula':'in_active_day_ratio + out_active_day_ratio - both_active_day_ratio = 1',
                  'absolute_tolerance':1e-12,'inspection':'Additional exploratory support diagnostic; not a globally exact identity.',
                  'rank_method':'NumPy matrix_rank on column-centered arrays, using its default SVD tolerance.',
                  'cohort':affine_support(raw),'samples':[]}
    for sample in range(3):
        values=np.array(raw[np.load(cache/f'train_indices_s{sample}.npy')])
        plane=np.isclose(values[:,10]+values[:,11]-values[:,12],1,rtol=0,atol=1e-12)
        subset=values[plane][:,[i for i in range(16) if i!=13]]
        affine_audit['samples'].append(dict(sample=sample,**affine_support(values),
            centered_rank_15=int(np.linalg.matrix_rank(values[:,[i for i in range(16) if i!=13]]-values[:,[i for i in range(16) if i!=13]].mean(axis=0))),
            on_plane_centered_rank=int(np.linalg.matrix_rank(subset-subset.mean(axis=0)))))
    write_json(out/'affine_support_audit.json',affine_audit)
    support=[]
    for w in winners.itertuples(index=False):
        model=np.load(cache/f'{w.id}.npz');train=np.load(cache/f'train_indices_s{w.sample}.npy')
        values=np.array(raw[train]);labels=model['train_labels']
        for j in range(int(w.k)):
            subset=values[labels==j]
            if not len(subset):continue
            constant=[FEATURES[c] for c in range(16) if np.ptp(subset[:,c])<1e-12]
            support.append(dict(id=w.id,component=j,hard_count=len(subset),
                hard_assignment_rank_15=int(np.linalg.matrix_rank(subset[:,[i for i in range(16) if i!=13]]-subset[:,[i for i in range(16) if i!=13]].mean(axis=0))),
                constant_transformed_features=';'.join(constant),
                fraction_on_direction_plane=affine_support(subset)['fraction_on_direction_plane'],
                fraction_no_inbound_days=float(np.mean(subset[:,7]==0)),fraction_no_outbound_days=float(np.mean(subset[:,8]==0)),
                fraction_single_active_day=float(np.mean(np.isclose(subset[:,0],np.log(2),rtol=0,atol=1e-12)))))
    pd.DataFrame(support).to_csv(out/'selected_component_support.csv',index=False)
    init=[];init_ari=[]
    primary=winners[winners['sample']==0]
    regularization_ari=[]
    for a,b in itertools.combinations(primary.itertuples(index=False),2):
        la=np.load(cache/f'{a.id}.npz')['evaluation_labels'];lb=np.load(cache/f'{b.id}.npz')['evaluation_labels']
        regularization_ari.append(dict(reg_a=a.reg_covar,reg_b=b.reg_covar,k_a=a.k,k_b=b.k,ari=float(adjusted_rand_score(la,lb))))
    pd.DataFrame(regularization_ari).to_csv(out/'regularization_winner_pairwise_ari.csv',index=False)
    for w in primary.itertuples(index=False):
        group=frame[(frame['sample']==0)&(frame.reg_covar==w.reg_covar)&(frame.k==w.k)&(frame.covariance==w.covariance)]
        init.extend(group.to_dict('records'))
        for a,b in itertools.combinations(group.itertuples(index=False),2):
            la=np.load(cache/f'{a.id}.npz')['evaluation_labels'];lb=np.load(cache/f'{b.id}.npz')['evaluation_labels']
            init_ari.append(dict(reg_covar=w.reg_covar,seed_a=a.optimizer_seed,seed_b=b.optimizer_seed,ari=float(adjusted_rand_score(la,lb))))
    pd.DataFrame(init).to_csv(out/'initialization_checks.csv',index=False)
    pd.DataFrame(init_ari).to_csv(out/'initialization_pairwise_ari.csv',index=False)
    sample_ari=[]
    for a,b in itertools.combinations(winners[winners.reg_covar==1e-5].itertuples(index=False),2):
        la=np.load(cache/f'{a.id}.npz')['evaluation_labels'];lb=np.load(cache/f'{b.id}.npz')['evaluation_labels']
        sample_ari.append(dict(sample_a=a.sample,sample_b=b.sample,k_a=a.k,k_b=b.k,ari=float(adjusted_rand_score(la,lb))))
    pd.DataFrame(sample_ari).to_csv(out/'sample_winner_pairwise_ari.csv',index=False)
    held=[]
    for w in winners.itertuples(index=False):
        group=grid[(grid['sample']==w.sample)&(grid.reg_covar==w.reg_covar)&grid.converged]
        best=group.sort_values('evaluation_mean_log_likelihood',ascending=False).iloc[0]
        held.append(dict(sample=w.sample,reg_covar=w.reg_covar,bic_winner_id=w.id,bic_winner_evaluation_mean=w.evaluation_mean_log_likelihood,
            maximum_evaluation_density_id=best.id,maximum_evaluation_mean=best.evaluation_mean_log_likelihood,
            same_winner=best.id==w.id))
    pd.DataFrame(held).to_csv(out/'heldout_diagnostic_comparison.csv',index=False)

    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(1,3,figsize=(12.5,4.1),layout='constrained')
    for ax,(reg,group) in zip(axes,grid[grid['sample']==0].groupby('reg_covar',sort=True)):
        for cov in COVS:
            g=group[group.covariance==cov].sort_values('k')
            ax.plot(g.k,(g.bic-group.bic.min())/1000,marker='o',markersize=3,label=cov)
            bad=g[g.converged!=True]
            if len(bad):ax.scatter(bad.k,(bad.bic-group.bic.min())/1000,marker='x',color='#b33a3a',zorder=5)
        ax.set(title=f'reg_covar = {reg:g}',xlabel='Number of components K',xticks=[1,3,5,7,10])
        ax.grid(alpha=.18)
    axes[0].set_ylabel('BIC above grid minimum (thousands)')
    axes[-1].legend(frameon=False,fontsize=9)
    fig.savefig(out/'primary_bic_sensitivity.png',dpi=200);fig.savefig(out/'primary_bic_sensitivity.svg');plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.2,4),layout='constrained')
    for reg,g in grid[(grid['sample']==0)&(grid.covariance=='full')].groupby('reg_covar'):
        g=g.sort_values('k');ax.plot(g.k,g.bic/1000,marker='o',label=f'reg = {reg:g}')
        bad=g[g.converged!=True]
        if len(bad):ax.scatter(bad.k,bad.bic/1000,marker='x',color='#b33a3a',zorder=5)
    ax.set(xlabel='Number of components K',ylabel='Full-covariance BIC (thousands)',xticks=range(1,11))
    ax.grid(alpha=.2);ax.legend(frameon=False)
    fig.savefig(out/'full_covariance_bic.png',dpi=200);fig.savefig(out/'full_covariance_bic.svg');plt.close(fig)

    winner_rows=[[int(w.sample),f'{w.reg_covar:g}',int(w.k),w.covariance,f'{w.bic:,.1f}',f'{w.ari_archived_k3_train:.4f}',
                  f'{w.ari_archived_k3_evaluation:.4f}',f'{w.evaluation_mean_log_likelihood:.4f}',int(w.components_at_regularization_floor)] for w in winners.itertuples(index=False)]
    primary_choices=', '.join(f'{w.reg_covar:g}: K{w.k}/{w.covariance}' for w in primary.itertuples(index=False))
    choice_interpretation=('The same K is selected at all three primary regularizations.' if primary.k.nunique()==1 else 'The selected K differs across the primary regularizations.')
    middle_choices=', '.join(f'sample {w.sample}: K{w.k}/{w.covariance}' for w in winners[winners.reg_covar==1e-5].itertuples(index=False))
    low_init=[r['ari'] for r in init_ari if r['reg_covar']==1e-6]
    lines=['# Week 2 results: GMM selection, agreement and sensitivity','',
        'Run date: 13 December 2026. These are new same-cohort analyses for author review, not frozen manuscript claims. The [protocol](PROTOCOL.md) was written before these fits but after the earlier exploratory findings.',
        '', 'The primary seed-74110 training sample is the same sample used on 7 December. Its reruns extend the initialization count, K range and regularization grid; they are not independent replication of the earlier sample. The two further training samples, common excluded evaluation set and detailed component checks provide additional same-cohort sensitivity evidence.',
        '', '## Selected models within each declared grid','',
        md(['Sample','Regularization','Selected K','Covariance','BIC','ARI vs archived K3: training','ARI vs archived K3: held out','Held-out mean log density','Components at covariance floor'],winner_rows),'',
        f'The primary choices are {primary_choices}. {choice_interpretation} Under the middle regularization, the choices across training samples are {middle_choices}. These are results of the expanded five-start design; the earlier K5/K6 summaries used K2-K6 and three initializations.',
        '',f'For the primary grid winners, training ARI against the archived annual K3 ranges from {primary.ari_archived_k3_train.min():.4f} to {primary.ari_archived_k3_train.max():.4f}. Pairwise agreement between the three primary regularization-selected solutions on the common holdout ranges from {min(r["ari"] for r in regularization_ari):.4f} to {max(r["ari"] for r in regularization_ari):.4f}; the individual comparisons are reported below.',
        '',
        'Lower scikit-learn BIC is preferred within each row\'s own K1-K10/covariance grid. Each model trains on 100,000 addresses; ARIs use exactly the same training or common 20,000 held-out addresses as the corresponding archived K3 labels. These archived labels are a descriptive comparator, not known truth; the annual model saw these addresses. The fifteen-feature sample-fitted K3 comparison is retained separately in the CSV.',
        '',f'A key additional diagnostic is that {100*affine_audit["cohort"]["fraction_on_direction_plane"]:.2f}% of cohort rows lie on the affine plane `in_active_day_ratio + out_active_day_ratio - both_active_day_ratio = 1` within tolerance 1e-12. The pooled fifteen-feature matrix is full rank, but the on-plane subsets have lower centered rank. This provides a concrete support-geometry issue to examine when interpreting regularization-floor components; full pooled rank alone is insufficient.',
        '', '## Full K-by-covariance BIC tables','']
    for (sample,reg),group in grid.groupby(['sample','reg_covar'],sort=True):
        pivot=group.pivot(index='k',columns='covariance',values='bic')[COVS]
        lines += [f'### Sample {sample}, regularization {reg:g}','',md(['K']+COVS,[[k]+[f'{r[c]:,.1f}' for c in COVS] for k,r in pivot.iterrows()]),'']
    boundary=winners[winners.k_at_upper_boundary]
    nfloor=int((selected.eigenvalue_near_regularization_floor==True).sum())
    lines += ['## Interpretation and numerical diagnostics','',
        f'The run contains {len(grid)} grid fits and {len(frame)-len(grid)} conditional initialization fits. {int((frame.status=="ok").sum())} fits succeeded and {int(frame.converged.fillna(False).sum())} report convergence. All failed rows and warning messages remain in the fit table.',
        '',f'{len(boundary)} of the five stratum winners are at K10, the upper tested boundary. These are finite-grid selections; a boundary minimum does not identify a resolved optimal K.',
        '',f'Across the five selected solutions, {nfloor} of {len(selected)} components have a minimum eigenvalue within 5% of the covariance regularization floor. Part of their fitted thickness is therefore supplied by regularization. There are {int(selected.hard_empty.sum())} hard-empty training components; the smallest soft effective count is {selected.effective_count.min():.1f}, and the largest covariance condition number is {selected.condition_number.max():.3g}. The issue can persist in nonempty components: convergence and component size alone do not establish an adequate continuous-density model.',
        '', 'BIC is evaluated at regularized EM estimates, not an unrestricted maximum-likelihood solution. Its usual large-sample model-selection interpretation requires assumptions that are problematic for singular mixtures and partly discrete or lower-dimensional feature support. A strongly negative BIC and a held-out density gain can both reflect concentration around that support; neither establishes behavioural cluster validity.',
        '', 'The global sampled matrix has rank 15 after removing the exact redundant coordinate. Individual subsets of addresses can still lie on lower-dimensional or partly discrete supports. The hard-assignment support table lists constant transformed coordinates, centered ranks and one-direction/single-active-day proportions; these are descriptive hard-cluster diagnostics, not posterior-weighted rank estimates.',
        '', '### Additional affine-support diagnostic','',
        f'Exploratory inspection found that {affine_audit["cohort"]["on_direction_plane"]:,} of {affine_audit["cohort"]["rows"]:,} cohort rows ({100*affine_audit["cohort"]["fraction_on_direction_plane"]:.2f}%) satisfy `in_active_day_ratio + out_active_day_ratio - both_active_day_ratio = 1` within absolute tolerance 1e-12. This is not a global identity: the exceptions are retained and not assumed to be data errors.',
        '',md(['Training sample','Rows on affine plane / 100,000','Centered rank of all 15 coordinates','Centered rank within plane'],[[r['sample'],r['on_direction_plane'],r['centered_rank_15'],r['on_plane_centered_rank']] for r in affine_audit['samples']]),'',
        'A full-rank pooled matrix can therefore contain a large lower-dimensional subset. Mixture components concentrating on that subset can need regularization even after the globally redundant coordinate is removed. The component-support table records the plane fraction for each selected hard-assigned component. This is an exploratory geometric explanation to check alongside posterior-weighted covariance diagnostics, not a proof that every floor flag has the same cause. Feature construction and any further reparameterization require a separately documented follow-up.',
        '', '### Agreement between primary regularization-selected solutions','',
        md(['Regularization pair','Selected K pair','ARI on common holdout'],[[f'{r["reg_a"]:g}/{r["reg_b"]:g}',f'{r["k_a"]}/{r["k_b"]}',f'{r["ari"]:.4f}'] for r in regularization_ari]),'',
        'These compare the full selected solutions, including any change in K. They do not isolate regularization at fixed K. Matching component counts would not by itself establish matching assignments.',
        '', '## Fixed-K3 estimator comparison','',
        md(['Covariance at reg=1e-5','BIC','ARI vs archived annual K3, training','ARI vs same-sample 15-feature K3, training'],
           [[r.covariance,f'{r.bic:,.1f}',f'{r.ari_archived_k3_train:.4f}',f'{r.ari_sample_k3_train:.4f}'] for r in fixed_k3[fixed_k3.reg_covar==1e-5].itertuples(index=False)]),'',
        'The selected model can have a different K, which itself affects agreement with K3. This fixed-K table helps distinguish that effect from the estimator comparison. The same-sample comparator shares the fifteen-feature representation, training addresses and scaler; the archived annual comparator additionally differs in representation and training scope. The fixed-K fits do not replace the unrestricted finite-grid selection.',
        '', '## Additional initialization checks','',
        md(['Regularization','Seed','K','Covariance','BIC','Converged','ARI vs archived K3, training'],[[f'{r["reg_covar"]:g}',r['optimizer_seed'],r['k'],r['covariance'],f'{r["bic"]:,.1f}',r['converged'],f'{r["ari_archived_k3_train"]:.4f}'] for r in init]),'',
        md(['Regularization','Seed pair','ARI on common holdout'],[[f'{r["reg_covar"]:g}',f'{r["seed_a"]}/{r["seed_b"]}',f'{r["ari"]:.4f}'] for r in init_ari]),'',
        f'At regularization 1e-6, the same selected K/covariance structure gives common-holdout ARIs of {min(low_init):.4f}-{max(low_init):.4f} across the three optimizer seeds. Thus the five-start optimizer search does not produce invariant assignments even with training data, scaler and model structure fixed. This is optimizer sensitivity, distinct from the sampling and regularization comparisons.', '',
        'These repeats refit only the primary grid winner\'s K/covariance at each regularization. They assess conditional optimizer sensitivity and do not show that the entire grid ranking is invariant across optimizer seeds.',
        '', '## Further samples and held-out density','',
        md(['Training samples','Selected K pair','Winner ARI on common holdout'],[[f'{r["sample_a"]}/{r["sample_b"]}',f'{r["k_a"]}/{r["k_b"]}',f'{r["ari"]:.4f}'] for r in sample_ari]),'',
        'The training samples overlap, and all evaluation addresses come from the same cohort. Different sample-specific scalers are part of these comparisons. Only the middle regularization was repeated across training samples, so sample-by-regularization interactions remain untested.',
        '', 'Held-out log density is evaluated without fitting the scaler or model on those addresses. It checks density generalization under this representation; it is not a behavioural validation score. The BIC winners were selected using training BIC, not the holdout. Because the holdout was inspected for the full grid, it is not an untouched future final test set. Rankings across different fitted scalings or regularizations are not merged.',
        '', '## Verification and paper implications','',
        f'The separate computational audit passed for {audit["checked_successful_fits"]} successful mixtures and three train-only scalers. Direct Cholesky mixture log densities, explicit BIC parameter counts, integer-pair ARIs, covariance eigenvalues, reconstructed indices and winner selection were checked. Maximum direct log-density error was {audit["maximum_direct_log_density_error"]:.3g}; maximum recalculated BIC error was {audit["maximum_recalculated_bic_error"]:.3g}. {tests_record["tests_run"]} focused ADAC tests passed, including {tests_record["week2_tests"]} Week 2 tests.',
        '', 'The roadmap\'s required GMM comparison is now available beyond diagonal covariance: full K-by-covariance tables, finite-grid selected models and matched-address K3 agreement. Scientific interpretation remains conditional on Gaussian density assumptions, regularization, candidate range and optimization. A different BIC-selected component count is not proof of a different number of behavioural groups. The original manuscript remains unchanged, and independent external statistical review remains outstanding.',
        '', '## Figures','',
        'Each curve uses the recorded finite BIC values. A red cross marks a fit that did not report convergence, if present; those fits remain visible but are excluded from the declared converged-candidate selection.','',
        '![Primary BIC sensitivity](../../results/adac/week2_gmm_20261213/primary_bic_sensitivity.png)','',
        '![Full covariance BIC curves](../../results/adac/week2_gmm_20261213/full_covariance_bic.png)','']
    (docs/'RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')
    primary_text='; '.join(f'regularization {w.reg_covar:g}: K{w.k}/{w.covariance}, BIC {w.bic:,.1f}, archived-K3 training ARI {w.ari_archived_k3_train:.4f}' for w in primary.itertuples(index=False))
    (docs/'WEEKLY_UPDATE_DRAFT.md').write_text('\n\n'.join([
        '# Week 2 research update draft','Prepared 13 December 2026. Draft only; not sent.',
        'The Week 2 GMM/BIC comparison is complete: 200 grid fits cover full and constrained covariance structures, K1-K10, three primary regularization settings and two further samples at the middle setting. Six additional fits check initialization sensitivity of the primary selected candidates. Every fit uses five initializations.',
        'Primary finite-grid selections: '+primary_text+'.',
        f'Agreement between the primary regularization-selected solutions on the common holdout ranges from {min(r["ari"] for r in regularization_ari):.4f} to {max(r["ari"] for r in regularization_ari):.4f}. At the lowest regularization, repeating the selected K/covariance with different optimizer seeds gives pairwise ARIs of {min(low_init):.4f}-{max(low_init):.4f}. The low agreement therefore cannot be attributed only to selecting different component counts.',
        f'The main caution is numerical interpretation. {len(boundary)} stratum winners occur at the upper K boundary, and {nfloor}/{len(selected)} selected components reach the declared covariance-floor flag. An additional support check found that {100*affine_audit["cohort"]["fraction_on_direction_plane"]:.2f}% of cohort rows satisfy an affine relation among three direction ratios. Dropping the globally redundant feature therefore does not guarantee that every component has a well-supported full-dimensional covariance. The completed tables support an estimator/representation-sensitivity discussion rather than a claim that BIC identifies the true behavioural K.',
        f'The package includes held-out density scores on 20,000 common addresses excluded from all three training samples, archived and sample-fitted K3 agreement, component diagnostics and a separate computational audit. {tests_record["tests_run"]} focused code tests passed. These checks do not replace independent statistical review.',
        'The next planned analysis is the Week 3 stability package: consolidate cluster-wise Jaccard and prediction strength, examine their distributional and sample sensitivity, and formalize the activity-stratified network permutation null. Responsibility remains with the author team; external statistical review is still required. The manuscript has not yet been rewritten with these results.'
    ])+'\n',encoding='utf-8')
    write_json(out/'figure_manifest.json',dict(producer_sha256=digest(Path(__file__)),figures={p.name:digest(p) for p in out.glob('*.png')}))
    print('Tables, figures, RESULTS.md and neutral-voice weekly draft written.')

if __name__=='__main__':main()
