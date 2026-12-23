"""Summarize Week 3 K3 stability and exploratory in-sample estimator comparison."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--jaccard',type=Path,required=True)
    p.add_argument('--prediction',type=Path,required=True)
    p.add_argument('--bridge',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    j=pd.read_csv(args.jaccard);j=j[j.k==3]
    b=pd.read_csv(args.bridge)
    # Paired direction scores; derive sample means directly from each sample file.
    rows=[]
    for seed in (74110,74111,74112):
        d=pd.read_csv(args.prediction/f'prediction_strength_{seed}.csv');d=d[d.k==3]
        rows.append((seed,((d.forward+d.reverse)/2).mean()))
    fig,axes=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    for x,seed in enumerate((74110,74111,74112)):
        for _,r in j[j.sample_seed==seed].iterrows():axes[0].scatter(x,r['mean'],s=50,color='#14847e')
        axes[1].scatter(x,rows[x][1],s=60,color='#b85831')
        subset=b[b.sample_seed==seed]
        axes[2].scatter(x+np.linspace(-.06,.06,len(subset)),subset.ari_in_sample,s=40,color='#385d8a',alpha=.7)
    titles=['Bootstrap Jaccard by K3 cluster','Mean paired prediction strength','MiniBatch–Lloyd agreement']
    for i,ax in enumerate(axes):
        ax.set_xticks(range(3),['74110','74111','74112']);ax.set_ylim(0,1.02)
        ax.set_xlabel('Week 3 sample seed');ax.set_title(titles[i],fontsize=11);ax.grid(axis='y',alpha=.2)
    axes[0].axhline(.75,color='#777777',linestyle='--',linewidth=1)
    axes[1].axhline(.8,color='#777777',linestyle='--',linewidth=1)
    axes[2].set_ylabel('In-sample ARI; three Lloyd seeds')
    fig.suptitle('K3: complementary checks, not interchangeable scores',fontsize=13)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.output,dpi=180);fig.savefig(args.output.with_suffix('.pdf'));plt.close(fig)


if __name__=='__main__':main()
