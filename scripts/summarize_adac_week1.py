"""Build descriptive old/new tables and figures from completed Week 1 fits."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def build(directory):
    if not (directory/'COMPLETE').exists():
        raise ValueError('Complete the fits before summarizing')
    current=pd.read_csv(directory/'subset_refit_ari.csv')
    baseline=Path('results/year_end_2022_count_cohort/referee_extension')
    old100=pd.read_csv(baseline/'annual_resampling.csv')
    old80=pd.read_csv(baseline/'population_resampling.csv')
    records=[]
    for name,old,col in [('100k',old100,'ari_annual'),('80pct',old80,'ari')]:
        for k in range(2,7):
            old_values=old[old.k==k][col].to_numpy()
            new_values=current[(current.split==0)&(current.scheme==name)&(current.k==k)].ari.to_numpy()
            records.append(dict(k=k,scheme=name,old_repeats=len(old_values),new_repeats=len(new_values),
                old_mean=float(old_values.mean()),old_min=float(old_values.min()),old_max=float(old_values.max()),
                new_mean=float(new_values.mean()),new_min=float(new_values.min()),new_max=float(new_values.max()),
                mean_difference=float(new_values.mean()-old_values.mean()),
                comparability='Matched evaluation/training addresses and sizes; reference, preprocessing and numerical representation differ.'))
    pd.DataFrame(records).to_csv(directory/'old_new_comparison.csv',index=False)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    fig,axes=plt.subplots(1,2,figsize=(13,5.4),sharey=True)
    colors=['#27659b','#bd6429','#4b8055']
    rng=np.random.default_rng(120612)
    for ax,groups,labels,title in [
        (axes[0],[(0,'100k'),(0,'80pct')],['100k training (30 repeats)','80% training (20 repeats)'],'Original 50k evaluation addresses'),
        (axes[1],[(0,'100k'),(1,'100k'),(2,'100k')],['Holdout seed 70492','Holdout seed 70493','Holdout seed 70494'],'100k training across three holdouts')]:
        for g,(split,scheme) in enumerate(groups):
            for k in range(2,7):
                values=current[(current.split==split)&(current.scheme==scheme)&(current.k==k)].ari.to_numpy()
                position=k+(g-(len(groups)-1)/2)*.24
                ax.boxplot([values],positions=[position],widths=.19,patch_artist=True,
                    showfliers=False,manage_ticks=False,
                    boxprops={'facecolor':colors[g],'alpha':.25,'edgecolor':colors[g]},
                    medianprops={'color':colors[g],'linewidth':1.5},
                    whiskerprops={'color':colors[g]},capprops={'color':colors[g]})
                ax.scatter(position+rng.uniform(-.055,.055,len(values)),values,s=9,color=colors[g],alpha=.55,zorder=3)
        ax.set_xticks(range(2,7));ax.set_xlabel('Number of clusters, K');ax.set_title(title,pad=12)
        ax.axhline(0,color='#888888',linewidth=.7,linestyle=':')
        ax.set_ylim(-.08,1.04);ax.grid(axis='y',alpha=.15)
        ax.legend(handles=[Patch(facecolor=colors[i],alpha=.4,label=label) for i,label in enumerate(labels)],
                  loc='lower right',fontsize=8,frameon=False)
    axes[0].set_ylabel('ARI against newly fitted, leakage-free reference')
    fig.suptitle('Week 1: training-subset sensitivity with train-only scaling',fontsize=13,y=.98)
    fig.text(.5,.015,'Dots are repeat scores; boxes show quartiles. Repeated fits reuse one cohort; these are not confidence intervals.',
             ha='center',fontsize=9)
    fig.tight_layout(rect=(0,.045,1,.94))
    for extension in ['png','svg']:
        fig.savefig(directory/f'ari_distributions.{extension}',dpi=180,bbox_inches='tight')
    plt.close(fig)
    manifest={'source_sha256':sha(directory/'subset_refit_ari.csv'),'producer_sha256':sha(Path(__file__)),
              'old_100k_sha256':sha(baseline/'annual_resampling.csv'),
              'old_80pct_sha256':sha(baseline/'population_resampling.csv'),
              'outputs':{name:sha(directory/name) for name in ['old_new_comparison.csv','ari_distributions.png','ari_distributions.svg']},
              'interpretation':'Descriptive perturbation distributions, not independent-data evidence or confidence intervals.'}
    (directory/'figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(pd.DataFrame(records).drop(columns=['comparability']).to_string(index=False))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    build(p.parse_args().directory)
