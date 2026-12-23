# Matched K3 Lloyd versus MiniBatch refits

Analysis date: 2026-12-15. This diagnostic retains the original sixteen features, including direction balance. It is separate from the GMM experiments and does not establish multimodality from 20--30 observations.

## Design

- The figure `results/adac/k3_lloyd_20261215/k3_histograms.png` shows the existing Week 1 primary K3 100k (30 fits) and 80% (20 fits) ARI distributions using the same bin boundaries and individual points. Both use the train-only MiniBatch reference.
- The 30 primary 100k subsets were regenerated in the same order from the original recorded seeds. Every training-index hash and holdout-index hash matched the Week 1 records.
- The same 50,000 addresses were excluded from every model fit and every newly fitted robust scaler. Nonnegative counts received the original `log1p` transformation. Each distinct training set had its own scaler.
- Each subset was fitted with scikit-learn KMeans `algorithm=lloyd`, `n_init=10`, `max_iter=300`, and seeds 492, 493 and 494. A separate Lloyd reference was fitted on the full non-evaluation pool with the same algorithm, `n_init=10`, and seed 492.
- The archived full-cohort MiniBatch K3 labels are a second, clearly separate reference. That historical model and its preprocessing had seen the evaluation features, so its ARI is a descriptive historical comparison, not a leakage-free reference.
- For an additional direct comparison, the earlier MiniBatch fit was recreated on each identical training subset and scaler; its ARI versus the recreated train-only MiniBatch reference matched each Week 1 value to 1e-12. Its held-out labels were compared directly to each Lloyd fit.
- Environment: numpy 1.26.4, pandas 2.3.1, scipy 1.13.1, scikit-learn 1.8.0; 3 numerical threads. Run-level CSV contains sampling and seed identifiers, index hashes, inertia and iterations. Local predictions and transformed matrix are not committed.

## Results

| Measure | Result |
|---|---|
| Lloyd vs train-only Lloyd reference, 90 fits | mean 0.9891; range 0.9760--0.9975 |
| Lloyd vs archived MiniBatch reference, same 90 fits | mean 0.9477; range 0.9237--0.9669 |
| Within-subset range across three seed-specific ARIs vs Lloyd reference | mean 0.00113; median 0.00099; maximum 0.00310 |
| Across-subset range of the 30 seed-averaged ARIs vs Lloyd reference | 0.01989; standard deviation 0.00506 |
| Direct within-subset pairwise ARI between Lloyd seed fits | mean 0.99875; minimum 0.99620 |
| Direct MiniBatch versus Lloyd, matched subset and training-only scaling | mean 0.8481; range 0.1647--0.9896 across 90 pairs |

For subset 25 (sampling seed 80517), the earlier MiniBatch ARI against its own train-only reference was 0.1508. The three Lloyd fits for that same subset scored 0.9843--0.9859 against the Lloyd reference, and the recreated MiniBatch labels versus these Lloyd labels scored 0.1647--0.1649. These values are different comparisons, not interchangeable scores.

The matched-estimator check also compares training inertia on the identical 100k data and scaler. Lloyd inertia was lower in all 90 pairs, with mean relative difference -1.02%; on subset 25 the difference was -10.13%. This is consistent with better optimization of the same K-means objective under the declared settings, but does not establish that the resulting partition is semantically more valid or isolate update rules from other optimizer differences.

For the separate exploratory bridge using the three Week 3 samples, see `docs/ADAC_WEEKS_0_TO_3_SYNTHESIS.md`. That in-sample experiment is not a new Lloyd bootstrap or prediction-strength analysis and includes overlap with the primary holdout.

The results are more consistent with a substantial dependence on estimator/optimization procedure than with large Lloyd seed or subset effects under this design. MiniBatch and Lloyd differ in more than random seed, including update rules, stopping behavior and computational budget; this comparison does not isolate one of those causes or establish a causal variance decomposition. The within-seed and between-subset ranges use different numbers of observations and should not be treated as directly estimated variance components. All observations reuse one holdout and one annual dataset. The Lloyd reference itself uses one optimizer seed.

There is no comparably low-ARI Lloyd group in these 90 fits (minimum 0.9760 against its train-only Lloyd reference). Therefore the requested conditional low-versus-high Lloyd centroid and wallet-transition analysis was not performed: selecting arbitrary extremes would not establish two groups. No wallet-level longitudinal transition is implied by an assignment comparison.

The 80% condition has only its existing MiniBatch histogram here; repeating full Lloyd for it remains unperformed because its training set contains approximately 1.97 million addresses per fit. The 30-subset comparison does not justify a definitive claim about unimodality, multimodality or behavior outside these settings. Independent statistical review and sensitivity to further holdouts, Lloyd reference seeds and computational budgets remain open.

## Files

- `comparison_runs.csv`: one row per Lloyd fit, both reference ARIs and direct paired MiniBatch--Lloyd ARI.
- `subset_seed_summary.csv`: per-subset ranges and means across Lloyd seeds.
- `within_subset_pairwise_seed_ari.csv`: pairwise held-out agreement across Lloyd seeds.
- `lloyd_comparison.png`: paired subset comparison and separate-reference view; the two panels use different scales.
- Reproducible producer, paired check, summary and figure scripts are `scripts/adac_lloyd_refit.py`, `scripts/adac_minibatch_paired_check.py`, `scripts/adac_lloyd_summary.py`, and `scripts/adac_lloyd_visuals.py`; each has CLI help. The producer uses a fresh output directory and verified local feature file, cohort, archived indices and historical K3 labels.

Three focused tests in `tests/test_adac_lloyd.py` passed. They cover hash reconstruction, holdout isolation for scaling, and repeatability of the Lloyd wrapper; they are not an independent audit of all empirical results.
