"""Plot paired Week 3 MiniBatch versus Lloyd results with sample boundaries."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary-root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();seeds=[74110,74111,74112]
    fig,axes=plt.subplots(2,3,figsize=(13,7.2),layout='constrained',sharex='row',sharey='row')
    for col,seed in enumerate(seeds):
        folder=a.summary_root/f'week3_lloyd_{seed}'
        ps=pd.read_csv(folder/'paired_prediction_strength.csv');j=pd.read_csv(folder/'paired_jaccard.csv')
        means=ps.groupby('k')[['minibatch_paired','lloyd_paired']].mean()
        axes[0,col].plot(means.index,means.minibatch_paired,marker='o',color='#c35a34',label='MiniBatch')
        axes[0,col].plot(means.index,means.lloyd_paired,marker='o',color='#117e7a',label='Lloyd')
        axes[0,col].axhline(.8,color='#777777',ls='--',lw=1)
        axes[0,col].set(title=f'Sample {seed}',xlabel='K',xticks=[2,3,4,5,6],ylim=(0,1.02))
        k3=j[j.k==3].groupby(['minibatch_cluster','lloyd_cluster'])[['minibatch_jaccard','lloyd_jaccard']].mean()
        for (_,row) in k3.iterrows():
            axes[1,col].plot([0,1],row.values,marker='o',color='#385d8a',alpha=.8)
        axes[1,col].axhline(.75,color='#777777',ls='--',lw=1)
        axes[1,col].set(xticks=[0,1],xticklabels=['MiniBatch','Lloyd'],xlim=(-.15,1.15),ylim=(0,1.02),xlabel='Matched reference clusters (K3)')
        for row in range(2):axes[row,col].grid(axis='y',alpha=.2)
    axes[0,0].set_ylabel('Mean paired prediction strength');axes[0,0].legend(fontsize=9)
    axes[1,0].set_ylabel('Mean bootstrap Jaccard')
    fig.suptitle('Same samples and perturbations: MiniBatch and Lloyd',fontsize=14)
    a.output.parent.mkdir(parents=True,exist_ok=True);fig.savefig(a.output,dpi=180)
    fig.savefig(a.output.with_suffix('.pdf'));plt.close(fig)


if __name__=='__main__':main()
