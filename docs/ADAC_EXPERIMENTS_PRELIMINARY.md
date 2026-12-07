# ADAC experiments: preliminary results

These experiments are exploratory, not final manuscript claims. Source feature SHA-256 is `7651023a9493f1dae1004f19a330182412c4a0eccbc643084cdb0daba4f1b6f5`. The feature and cohort wallet sets match but their row orders differ. The archived K3 label array SHA-256 `efb7359b926ceaa3497a2aa16c318b95919c22d7592a4e5649493dc472e633e4` matches the earlier annual manifest and follows the feature file row order.

## Leakage-free refit replication

The 100k-subset experiment was rerun with scikit-learn 1.8.0, numpy 1.26.4 and pandas 2.3.1. All 100 reported ARI values agree with the earlier scikit-learn 1.6.0 run to the precision recorded in the CSV. This is not a replication across independent evaluation splits or environments generally. Results and settings are in `results/adac/refit_pinned/`.

## GMM/BIC

On a fixed 100,000-address sample, K2--K6 and spherical, diagonal, tied and full covariance were compared (three initializations, seed 492, `reg_covar=1e-6`). All 20 fits reported convergence. The smallest scikit-learn BIC (smaller is better) is K5/full, -3,508,234.9. A repeated K5/full fit yields ARI 0.0572 against archived full-cohort K3 on those same sampled addresses. **The candidate matrix has numerical rank 15, not 16**: `in_active_day_ratio - out_active_day_ratio` equals `in_out_day_balance` to a maximum absolute residual of 3.83e-16 in the sample. Thus the full-dimensional continuous Gaussian covariance is singular before regularization; the resulting BIC can depend strongly on `reg_covar`. Do not use this BIC ranking as a defensible model-selection conclusion. Drop the redundant coordinate and repeat, check regularization sensitivity and component sizes. The candidate K range is bounded, scaling was fitted on the sample, and Gaussian likelihoods may fit non-Gaussian structure poorly. More initializations and held-out evaluation are required before interpretation.

## Bootstrap and prediction strength

After removing `in_out_day_balance`, the 15-feature comparison selected K5/full at `reg_covar=1e-6` (BIC -2,360,037.4; ARI against archived K3 0.0593), but K6/full at `reg_covar=1e-4` (BIC -1,498,067.9; ARI 0.1406). Each is selected only among K2--K6 at its own regularization; K6 is the upper boundary. The shift illustrates sensitivity, not a choice between two verified truths. Component collapse, non-Gaussianity and further covariance and held-out checks remain open. Tables are in `results/adac/gmm_15_features/` and `results/adac/gmm_15_features_reg1e4/`.

For each K, 100 bootstrap resamples of the same 100k sample were fitted with train-specific robust scaling. Each original sample cluster is compared to its highest-Jaccard bootstrap cluster on unique sampled addresses; bootstrap multiplicity affects fitting but not set overlap. Cluster labels correspond to the sample-fitted reference and need not equal archived annual labels. For K3, mean cluster-wise Jaccard scores were 0.760, 0.819 and 0.877. Results are descriptive; report distributions, cluster sizes and uncertainty, and compare other samples before publication.

Prediction strength uses 100 random 50/50 splits of the same sample, independently fitted scalers and models, and the minimum coassignment proportion across test-fitted clusters. Mean K2--K6 prediction strengths were 0.676, 0.693, 0.576, 0.494 and 0.420 respectively. None meets a provisional 0.8 threshold on the mean. No threshold is a universal proof of cluster validity; sampling, split, preprocessing and model optimization all affect these results. Repeated splits reuse observations, not independent datasets. Full tables are in `results/adac/stability_100_repeats/`.

## Reproduction and tests

Run `scripts/adac_stability_experiments.py --help` and `scripts/adac_gmm_reference_check.py --help` for explicit arguments; both need the verified local features and published cohort. Tables, settings and the archived-label comparison are in `results/adac/gmm_stability_100k/`. The scripts refuse to overwrite existing output. Focused tests `python -m unittest discover -s tests -p 'test_adac*.py' -v` passed (five tests). These tests do not independently validate the full statistical pipeline.

Remaining: independent reviewer audit and additional simulation tests; more bootstrap/split replicates; complete ADAC literature review and BibTeX; assess BIC degeneracy and regularization; review computational cost and manuscript implications. No submission, release or preprint has been made.
