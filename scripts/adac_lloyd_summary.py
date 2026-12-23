"""Summarize seed versus sample sensitivity and matched holdout transitions."""
import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from adac_week1_refit import FEATURES, split_indices


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--explore-extremes',action='store_true',help='Exploratory low/high comparison even without evidence of distinct groups')
    args=p.parse_args(); root=args.run_dir;cache=root/'local_cache'
    if not (root/'COMPLETE').exists():raise ValueError('Expected complete set of fits')
    d=pd.read_csv(root/'run_results.csv')
    if len(d)!=90:raise ValueError('Expected 30 subsets x 3 seeds')
    paired_path=root/'matched_algorithm_comparison.csv'
    if paired_path.exists():
        paired=pd.read_csv(paired_path)
        extra=['replicate','lloyd_seed','ari_minibatch_vs_lloyd','verified_minibatch_ari','minibatch_inertia','lloyd_vs_minibatch_relative_inertia']
        merged=d.merge(paired[extra],left_on=['replicate','optimizer_seed'],right_on=['replicate','lloyd_seed'],validate='one_to_one').drop(columns='lloyd_seed')
        merged.to_csv(root/'comparison_runs.csv',index=False)
    groups=d.groupby('replicate').ari_lloyd_reference
    agg=groups.agg(['mean','min','max','std']);agg['within_seed_ari_range']=agg['max']-agg['min']
    agg.to_csv(root/'subset_seed_summary.csv')
    pair=[]
    for rep in sorted(d.replicate.unique()):
        for a,b in combinations([492,493,494],2):
            x=np.load(cache/f'pred_r{rep}_s{a}.npz')['labels'];y=np.load(cache/f'pred_r{rep}_s{b}.npz')['labels']
            pair.append(dict(replicate=rep,seed_a=a,seed_b=b,ari=adjusted_rand_score(x,y)))
    pd.DataFrame(pair).to_csv(root/'within_subset_pairwise_seed_ari.csv',index=False)
    print('within subset mean ARI range',agg.within_seed_ari_range.mean());print('between subset range of mean ARI',agg['mean'].max()-agg['mean'].min())
    if not args.explore_extremes:return
    choices=[]
    for name,rep in [('low',int(agg['mean'].idxmin())),('high',int(agg['mean'].idxmax()))]:
        g=d[d.replicate==rep].copy();chosen=g.iloc[(g.ari_lloyd_reference-agg.loc[rep,'mean']).abs().argmin()]
        choices.append(dict(group=name,replicate=rep,optimizer_seed=int(chosen.optimizer_seed),
                            subset_mean_ari=float(agg.loc[rep,'mean']),chosen_ari=float(chosen.ari_lloyd_reference)))
    a,b=[np.load(cache/f'pred_r{c["replicate"]}_s{c["optimizer_seed"]}.npz')['mapped'] for c in choices]
    counts=pd.crosstab(pd.Series(a,name='low_mapped'),pd.Series(b,name='high_mapped'),dropna=False).reindex(index=range(3),columns=range(3),fill_value=0)
    counts.to_csv(root/'low_high_holdout_crosstab.csv')
    matrix=np.load(cache/'transformed.npy',mmap_mode='r');evaluation,_=split_indices(len(matrix),70492)
    z=np.asarray(matrix[evaluation]);cols=['active_days_observed','activity_span_days','activity_density','total_tx','tx_concentration_ratio','in_active_day_ratio','out_active_day_ratio']
    data={name:np.expm1(z[:,FEATURES.index(name)]) if name in ('active_days_observed','activity_span_days','total_tx') else z[:,FEATURES.index(name)] for name in cols}
    f=pd.DataFrame(data);f['low_cluster']=a;f['high_cluster']=b
    profiles=f.groupby(['low_cluster','high_cluster'])[cols].median();profiles.insert(0,'wallet_count',f.groupby(['low_cluster','high_cluster']).size());profiles.reset_index().to_csv(root/'low_high_transition_profiles.csv',index=False)
    (root/'comparison_selection.json').write_text(json.dumps({'selected':choices,'matching':'Hungarian centroid distances after transforming each centroid into reference robust-scaled space',
       'caution':'Exploratory extremes selected after observing ARI; no causal transition or significance inference.'},indent=2),encoding='utf-8')
    print(json.dumps(choices,indent=2));print('within subset mean ARI range',agg.within_seed_ari_range.mean());print('between subset range of mean ARI',agg['mean'].max()-agg['mean'].min())


if __name__=='__main__':main()
