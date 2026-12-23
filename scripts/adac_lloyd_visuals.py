"""Plot Week 1 K3 histograms and matched Lloyd refits without modality claims."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--week1',type=Path,required=True)
    p.add_argument('--lloyd',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    old=pd.read_csv(args.week1);old=old[(old['split']==0)&(old.k==3)]
    edges=np.linspace(-0.1,1,12)
    fig,axes=plt.subplots(2,1,figsize=(8,6),sharex=True,sharey=True,layout='constrained')
    for ax,scheme,color in zip(axes,['100k','80pct'],['#197e79','#c65c37']):
        values=old[old.scheme==scheme].ari.to_numpy()
        ax.hist(values,bins=edges,color=color,edgecolor='white',alpha=.8)
        jitter=np.random.default_rng(492).uniform(-.42,-.14,len(values))
        ax.scatter(values,jitter,color='#202020',s=14,clip_on=False,zorder=3)
        ax.set_title(f'{scheme} training subsets (n={len(values)})',loc='left',fontsize=11)
        ax.set_ylabel('Number of fits');ax.grid(axis='y',alpha=.2)
    axes[-1].set_xlabel('ARI against train-only MiniBatchKMeans reference')
    fig.suptitle('K3 subset refits: identical histogram bins; each mark is one fit',fontsize=12)
    fig.savefig(args.out/'k3_histograms.png',dpi=180);fig.savefig(args.out/'k3_histograms.pdf');plt.close(fig)
    if args.lloyd:
        d=pd.read_csv(args.lloyd);fig,axes=plt.subplots(1,2,figsize=(11,5),layout='constrained')
        for rep,g in d.groupby('replicate'):
            g=g.sort_values('optimizer_seed');j=np.random.default_rng(int(rep)).uniform(-.13,.13,len(g))
            axes[0].plot(np.full(len(g),rep)+j,g.ari_lloyd_reference,color='#087e83',alpha=.3,linewidth=.7)
            axes[0].scatter(np.full(len(g),rep)+j,g.ari_lloyd_reference,color='#087e83',s=16)
            axes[0].scatter(rep,g.week1_minibatch_ari.iloc[0],marker='x',color='#bd4b28',s=22)
        axes[0].set(xlabel='Matched 100k subset (replicate)',ylabel='ARI against own algorithm reference',title='Lloyd seeds and prior MiniBatch fits')
        axes[0].scatter([],[],color='#087e83',label='Lloyd: train-only Lloyd reference');axes[0].scatter([],[],marker='x',color='#bd4b28',label='MiniBatch: train-only MiniBatch reference');axes[0].legend(fontsize=8)
        axes[1].scatter(d.ari_archive_reference,d.ari_lloyd_reference,color='#087e83',alpha=.55,s=24)
        axes[1].plot([.90,1.0],[.90,1.0],color='#9b4d32',linestyle='--',linewidth=1)
        axes[1].set(xlim=(.90,1.005),ylim=(.90,1.005),xlabel='ARI against archived MiniBatch reference',ylabel='ARI against train-only Lloyd reference',title='Same fit, two different references')
        for ax in axes:ax.grid(alpha=.2)
        fig.savefig(args.out/'lloyd_comparison.png',dpi=180);fig.savefig(args.out/'lloyd_comparison.pdf');plt.close(fig)


if __name__=='__main__':main()
