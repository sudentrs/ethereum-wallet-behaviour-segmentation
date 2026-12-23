"""Assemble completed, verified matched Week 3 outputs without wallet-level data."""
import argparse
import json
import platform
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn

from adac_leakage_free_refit import digest


FILES=['settings.json','jaccard.csv','prediction_strength.csv','reference_matches.csv',
       'paired_jaccard.csv','paired_prediction_strength.csv','paired_summary.csv',
       'COMPLETE','summary_COMPLETE','score_audit.json']


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();bundles=[]
    for seed in (74110,74111,74112):
        source=args.source_root/f'week3_lloyd_{seed}'
        for name in FILES:
            if not (source/name).is_file():raise FileNotFoundError(source/name)
        config=json.loads((source/'settings.json').read_text(encoding='utf-8'))
        audit=json.loads((source/'score_audit.json').read_text(encoding='utf-8'))
        if config['samples']!=[seed] or config['ks']!=[2,3,4,5,6] or config['repeats']!=100 or not audit['passed']:
            raise ValueError('Incomplete or incorrect sample settings/audit')
        pred=pd.read_csv(source/'prediction_strength.csv');jac=pd.read_csv(source/'jaccard.csv')
        if len(pred)!=500 or len(jac)!=2000 or pred.duplicated(['sample_seed','k','replicate']).any():raise ValueError('Unexpected row count or duplicate')
        if len(pd.read_csv(source/'paired_prediction_strength.csv'))!=500 or len(pd.read_csv(source/'paired_jaccard.csv'))!=2000:raise ValueError('Unexpected paired result count')
        bundles.append((seed,source,config))
    args.output.mkdir(parents=True,exist_ok=False)
    outputs={}
    for seed,source,_ in bundles:
        target=args.output/f'sample_{seed}';target.mkdir()
        for name in FILES:
            shutil.copy2(source/name,target/name);outputs[str((target/name).relative_to(args.output))]=digest(target/name)
    for name in ('paired_prediction_strength.csv','paired_jaccard.csv','paired_summary.csv','reference_matches.csv'):
        path=args.output/('all_'+name)
        pd.concat([pd.read_csv(src/name) for _,src,_ in bundles],ignore_index=True).to_csv(path,index=False)
        outputs[path.name]=digest(path)
    root=Path(__file__).resolve().parents[1]
    scripts=['adac_week3_lloyd.py','summarize_adac_week3_lloyd.py','audit_adac_week3_lloyd.py','plot_adac_week3_lloyd.py']
    manifest={'sample_seeds':[s for s,_,_ in bundles],'rows_per_sample':{'prediction':500,'jaccard':2000},
        'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,
        'script_sha256':{name:digest(root/'scripts'/name) for name in scripts},'outputs_sha256':outputs,
        'note':'No raw wallet features, individual wallet IDs, fitted models or prediction caches are included.'}
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    (args.output/'COMPLETE').write_text('completed and audited\n',encoding='utf-8')


if __name__=='__main__':main()
