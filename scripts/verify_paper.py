"""Check the frozen paper results and current manuscript without raw input data."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.apply_network_holm_correction import holm
from scripts.finalize_year_end_validation import validate_network

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/year_end_2022_count_cohort'


def validate_inputs(root, expected):
    for name, wanted in expected.items():
        path = root / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            raise ValueError(f'Result input changed: {name}; review the corresponding paper values')


def check_tex(path):
    text = path.read_text(encoding='utf8')
    refs = set(re.findall(r'\\ref\{([^}]+)\}', text))
    labels = re.findall(r'\\label\{([^}]+)\}', text)
    assert refs <= set(labels), (path, refs - set(labels))
    assert len(labels) == len(set(labels)), path
    for name in re.findall(r'\\(?:includegraphics|input)(?:\[[^\]]*\])?\{([^}]+)\}', text):
        assert (path.parent / name).is_file(), name
    clean = re.sub(r'(?m)(?<!\\)%.*$', '', text)
    clean = re.sub(r'\\[{}]', '', clean)
    depth = 0
    for char in clean:
        depth += (char == '{') - (char == '}')
        assert depth >= 0, path
    assert depth == 0, path
    assert sorted(re.findall(r'\\begin\{([^}]+)\}', clean)) == sorted(re.findall(r'\\end\{([^}]+)\}', clean))
    assert '??' not in text and '@@' not in text
    return text


def main():
    manifest = json.loads((ROOT / 'results/manifest.json').read_text(encoding='utf8'))
    validate_inputs(ROOT, {n: v['sha256'] for n, v in manifest['files'].items()})
    inputs = json.loads((ROOT / 'overleaf/manuscript_inputs.json').read_text(encoding='utf8'))
    validate_inputs(ROOT, inputs['input_sha256'])
    status = json.loads((ROOT / 'results/year_end_2022_full_cohort/status.json').read_text())
    assert status['complete'] and status['remaining'] == 0
    assert status['included'] == 2508997
    assert status['included'] + status['excluded'] == status['population'] == 2738243

    fit = pd.read_csv(BASE / 'annual/annual_fit_runs.csv')
    seed = pd.read_csv(BASE / 'annual/annual_seed_stability.csv')
    assert len(fit) == len(seed) == 15
    assert not fit.duplicated(['k', 'seed']).any()
    profile = pd.read_csv(BASE / 'annual/profiles_k3/annual_exact_raw_profiles_seed492_k3.csv')
    assert profile.groupby('cluster').n.first().sum() == 2508997

    original = pd.read_csv(BASE / 'network_comparison/network_comparison.csv')
    network_manifest = json.loads((BASE / 'network_comparison/manifest.json').read_text())
    validate_network(original, network_manifest)
    np.testing.assert_allclose(original.excess, original.observed - original.null_mean)
    ext = BASE / 'referee_extension'
    network = pd.read_csv(ext / 'network_all_tests.csv')
    combined = pd.read_csv(ext / 'network_extension_with_global_correction.csv')
    original_combined = pd.read_csv(ext / 'network_original_with_global_correction.csv')
    assert len(network) == len(combined) == 216
    assert not network.duplicated(['month', 'partition', 'variant', 'null']).any()
    np.testing.assert_allclose(network.excess, network.observed - network.null_mean)
    np.testing.assert_allclose(network.p_holm_216, holm(network.p.to_numpy()))
    corrected = holm(np.r_[original.p_raw, network.p])
    np.testing.assert_allclose(combined.p_holm_300, corrected[84:])
    np.testing.assert_allclose(original_combined.p_holm_300, corrected[:84])

    annual = pd.read_csv(ext / 'annual_resampling.csv')
    population = pd.read_csv(ext / 'population_resampling.csv')
    algorithms = pd.read_csv(ext / 'annual_algorithms.csv')
    assert len(annual) == 150 and len(population) == 100 and len(algorithms) == 36
    assert annual.groupby('k').size().eq(30).all()
    assert population.groupby('k').size().eq(20).all()
    candidate = pd.read_csv(ext / 'candidate_threshold_comparison.csv').set_index('threshold')
    assert candidate.loc[10, 'threshold_addresses'] == 2738243
    assert candidate.loc[10, ['candidate_only', 'threshold_only']].eq(0).all()

    monthly = BASE / 'monthly_k2_k6'
    returns = pd.read_csv(monthly / 'heldout_two_step_returns.csv')
    persistence = pd.read_csv(monthly / 'heldout_persistence.csv')
    assert len(returns) == 20 and len(persistence) == 25
    np.testing.assert_allclose(returns.p_holm_all_tests, holm(returns.p.to_numpy()))
    assert returns[returns.k.eq(2)].p.eq(1).all()
    np.testing.assert_allclose(persistence.kappa,
                               (persistence.observed - persistence.chance) / (1 - persistence.chance))
    counts = pd.read_csv(ext / 'participation_transition_counts.csv', index_col=0)
    probabilities = pd.read_csv(ext / 'participation_transition_probabilities.csv', index_col=0)
    assert counts.to_numpy().sum() == 5 * 2508997
    np.testing.assert_allclose(probabilities.sum(axis=1), 1)
    np.testing.assert_allclose(probabilities, counts.to_numpy() / counts.sum(axis=1).to_numpy()[:, None])
    scores = pd.read_csv(ext / 'participation_prediction_scores.csv')
    pooled = pd.read_csv(ext / 'participation_pooled_scores.csv').set_index('model')
    assert not scores.duplicated(['month', 'group', 'model']).any()
    for model, frame in scores[scores.group.eq('all')].groupby('model'):
        row = pooled.loc[model]
        for metric in ['brier', 'log_loss']:
            np.testing.assert_allclose(row[metric], np.average(frame[metric], weights=frame.n))
        np.testing.assert_allclose(row.auc, frame.auc.mean())
        assert row.n == frame.n.sum()

    signals = BASE / 'signals'
    resolution = pd.read_csv(signals / 'signal_model_resolution.csv')
    agreement = pd.read_csv(signals / 'cross_representation_agreement.csv')
    timing = pd.read_csv(signals / 'timing_surrogate_tests.csv')
    blocks = pd.read_csv(ext / 'spectral_block_tests.csv')
    assert len(resolution) == 30 and len(agreement) == 75 and len(timing) == 3 and len(blocks) == 9
    np.testing.assert_allclose(timing.p_holm_3, holm(timing.p.to_numpy()))
    np.testing.assert_allclose(blocks.p_holm_9, holm(blocks.p.to_numpy()))

    main_text = check_tex(ROOT / 'overleaf/main.tex')
    supplement = check_tex(ROOT / 'overleaf/supplementary.tex')
    abstract = main_text.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
    assert 100 <= len(abstract.split()) <= 250
    citations = list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}', main_text) for k in group.split(',')))
    assert citations == re.findall(r'\\bibitem\{([^}]+)\}', main_text)
    assert main_text.count(r'\begin{table') == 8
    assert supplement.count(r'\begin{table') == 12
    print(json.dumps({'checks_passed': True, 'cohort': 2508997,
                      'frozen_files': len(manifest['files']), 'annual_fits': 15,
                      'network_tests': 300, 'monthly_return_tests': 20,
                      'signal_fits': 30, 'participation_models': len(pooled)}, indent=2))


if __name__ == '__main__':
    main()
