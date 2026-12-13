# Week 2 GMM outputs

Run date: 13 December 2026. Refer to `docs/adac_week2/PROTOCOL.md` for the design and `docs/adac_week2/RESULTS.md` for the generated results and interpretation after completion.

The core outputs are:

- `gmm_fits.csv`: every grid and conditional-initialization fit, including failed rows, warnings, train BIC, held-out density and two separately labelled K3 ARI comparisons.
- Five `bic_matrix_*.csv` files: K-by-covariance BIC tables, ranked separately by training sample and regularization setting.
- `selected_models.json` / `.csv`: minimum-BIC converged finite candidate within each grid, finite minimum including nonconvergence, and upper-boundary flags.
- `component_diagnostics.csv` and `selected_component_diagnostics.csv`: weights, effective counts, hard counts, eigenvalues, condition numbers and diagnostic flags.
- `selected_component_support.csv`: descriptive hard-assignment support checks for selected models, including constant features and one-direction/single-day proportions. These are not posterior-weighted rank estimates.
- `affine_support_audit.json`: an additional exploratory affine-support check on the full cohort and each training sample, distinguishing full pooled rank from lower-dimensional subsets.
- `initialization_checks.csv`, `initialization_pairwise_ari.csv` and `sample_winner_pairwise_ari.csv`: conditional seed and same-cohort sample sensitivity.
- `regularization_winner_pairwise_ari.csv`: common-holdout agreement between the three primary regularization-selected solutions, including any change in selected K.
- `fixed_k3_comparison.csv`: primary-sample K3 fits, separating the fixed-K estimator comparison from the selected model's potentially different component count.
- `heldout_diagnostic_comparison.csv`: BIC selection versus the highest inspected held-out density, without using held-out scores to choose the declared BIC winner.
- `settings.json`, `input_audit.json`, `computational_audit.json`, `tests_record.json`, `completion.json`, and `package_verification.json`: provenance and distinct levels of completion.
- BIC figures and `figure_manifest.json`.

`local_cache/` contains address indices, scaled matrices, sample-fitted K3 predictions, mixture parameters and per-address scores. These large files remain local and ignored. Reproduction requires the hash-verified cohort, raw features, annual labels/manifest and Week 1 transformed matrix described in the protocol. Compact CSV/JSON records are reviewable without distributing raw address-level caches.

Lower scikit-learn BIC is better within a declared grid. Four covariance structures are compared, not the full mclust fourteen-model collection. A selected K is not automatically a count of behavioural groups. Numerical flags, optimizer sensitivity, finite K range and same-cohort evaluation remain part of interpretation. No original manuscript values are overwritten.

The fit table's `evaluation_log_likelihood_se` is the per-address standard deviation divided by the square root of 20,000. It is a naive IID standard-error calculation, not an adjustment for wallet dependence, repeated model inspection or sample selection; the report does not use it to construct confidence intervals or significance claims.
