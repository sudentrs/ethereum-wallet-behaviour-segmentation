"""Check the completed Week 2 package and record file hashes."""
import argparse
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
try:
    from .adac_leakage_free_refit import digest
    from .adac_week1_refit import write_json
    from .audit_adac_week1 import pair_count_ari
except ImportError:
    from adac_leakage_free_refit import digest
    from adac_week1_refit import write_json
    from audit_adac_week1 import pair_count_ari

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--figures-reviewed',action='store_true',help='Record a completed visual inspection of the PNG figures.')
    args=parser.parse_args();out=args.directory.resolve();docs=ROOT/'docs/adac_week2'
    fits=pd.read_csv(out/'gmm_fits.csv');settings=json.loads((out/'settings.json').read_text())
    completion=json.loads((out/'completion.json').read_text());audit=json.loads((out/'computational_audit.json').read_text())
    assert audit['passed'] and completion['fitting_complete'] and completion['computational_audit_complete']
    expected=set()
    for sample in range(3):
        for reg in ([1e-6,1e-5,1e-4] if sample==0 else [1e-5]):
            for k in range(1,11):
                for cov in ['spherical','diag','tied','full']:
                    expected.add(f'grid_s{sample}_r{reg:g}_k{k}_{cov}_seed492')
    assert set(fits[fits.phase=='grid'].id)==expected and len(expected)==200
    assert not fits.id.duplicated().any() and completion['grid_fits']==200
    assert sum(fits.phase=='initialization_check')==completion['conditional_initialization_fits']==6
    assert settings['script_sha256']==digest(ROOT/'scripts/adac_week2_gmm.py')
    assert settings['protocol_sha256']==digest(docs/'PROTOCOL.md')
    for name in ['README.md','PROTOCOL.md','RESULTS.md','WEEKLY_UPDATE_DRAFT.md']:
        content=(docs/name).read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)',content):
            if not target.startswith(('http://','https://')):
                assert (docs/target.split('#')[0]).exists(),(name,target)
        if name=='WEEKLY_UPDATE_DRAFT.md':assert not re.search(r'\b(we|our|us)\b',content,re.I)
    assert len(list(out.glob('bic_matrix_*.csv')))==5
    assert len(pd.read_csv(out/'initialization_checks.csv'))==9
    assert len(pd.read_csv(out/'initialization_pairwise_ari.csv'))==9
    assert len(pd.read_csv(out/'sample_winner_pairwise_ari.csv'))==3
    assert len(pd.read_csv(out/'regularization_winner_pairwise_ari.csv'))==3
    affine=json.loads((out/'affine_support_audit.json').read_text())
    inputs=json.loads((out/'input_audit.json').read_text())
    raw=np.load(ROOT/inputs['paths']['matrix'],mmap_mode='r')
    # Count the affine-support relation again using a different algebraic arrangement.
    score=raw[:,10]-(1+raw[:,12]-raw[:,11])
    assert int(np.count_nonzero(np.abs(score)<=1e-12))==affine['cohort']['on_direction_plane']
    for sample in affine['samples']:
        indices=np.load(out/'local_cache'/f'train_indices_s{sample["sample"]}.npy')
        assert int(np.count_nonzero(np.abs(score[indices])<=1e-12))==sample['on_direction_plane']
    winners=pd.read_csv(out/'selected_models.csv')
    for r in pd.read_csv(out/'initialization_pairwise_ari.csv').itertuples(index=False):
        w=winners[(winners['sample']==0)&(winners.reg_covar==r.reg_covar)].iloc[0]
        predictions=[]
        for seed in [r.seed_a,r.seed_b]:
            match=fits[(fits['sample']==0)&(fits.reg_covar==r.reg_covar)&(fits.k==w.k)&(fits.covariance==w.covariance)&(fits.optimizer_seed==seed)].iloc[0]
            predictions.append(np.load(out/'local_cache'/f'{match.id}.npz')['evaluation_labels'])
        assert abs(pair_count_ari(*predictions)-r.ari)<1e-12
    for r in pd.read_csv(out/'sample_winner_pairwise_ari.csv').itertuples(index=False):
        predictions=[]
        for sample in [r.sample_a,r.sample_b]:
            w=winners[(winners['sample']==sample)&(winners.reg_covar==1e-5)].iloc[0]
            predictions.append(np.load(out/'local_cache'/f'{w.id}.npz')['evaluation_labels'])
        assert abs(pair_count_ari(*predictions)-r.ari)<1e-12
    for r in pd.read_csv(out/'regularization_winner_pairwise_ari.csv').itertuples(index=False):
        predictions=[]
        for reg in [r.reg_a,r.reg_b]:
            w=winners[(winners['sample']==0)&(winners.reg_covar==reg)].iloc[0]
            predictions.append(np.load(out/'local_cache'/f'{w.id}.npz')['evaluation_labels'])
        assert abs(pair_count_ari(*predictions)-r.ari)<1e-12
    tests=json.loads((out/'tests_record.json').read_text());assert tests['passed'] and tests['tests_run']==18
    assert tests['test_source_sha256']==digest(ROOT/'tests/test_adac_week2.py')
    assert tests['log_sha256']==digest(out/'tests_output.txt')
    assert audit['verifier_sha256']==digest(ROOT/'scripts/audit_adac_week2.py')
    figure_manifest=json.loads((out/'figure_manifest.json').read_text())
    assert figure_manifest['producer_sha256']==digest(ROOT/'scripts/summarize_adac_week2.py')
    for filename,checksum in figure_manifest['figures'].items():assert digest(out/filename)==checksum
    artifact_paths=[p for p in out.iterdir() if p.is_file() and p.name!='package_verification.json']+list(docs.glob('*.md'))
    artifact_paths += [ROOT/'scripts'/name for name in ['adac_week2_gmm.py','audit_adac_week2.py','summarize_adac_week2.py','verify_adac_week2_package.py']]
    artifact_paths.append(ROOT/'tests/test_adac_week2.py')
    write_json(out/'package_verification.json',dict(passed=True,grid_complete=True,computational_audit_passed=True,
        required_tables_present=True,derived_pairwise_aris_recalculated=True,weekly_draft_uses_neutral_voice=True,tests_passed=18,
        independent_external_review=False,figures_visually_reviewed=args.figures_reviewed,
        files={str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in sorted(artifact_paths)}))
    print(f'Package verified: {len(artifact_paths)} artifacts; 200 grid fits and six conditional fits.')

if __name__=='__main__':main()
