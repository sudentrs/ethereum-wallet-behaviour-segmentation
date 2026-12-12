# Week 1 leakage-free refit artifacts

Run on 12 December 2026 with the recorded scikit-learn 1.8.0 environment. The experiment contains 450 subset fits, 15 references and 93 distinct train-fitted scalers. The primary evaluation set is identical to the original 50k address-index array. Two additional 50k holdouts are analyzed separately.

See [the protocol](../../../docs/adac_week1/PROTOCOL.md) and [the results report](../../../docs/adac_week1/RESULTS.md).

| File | Purpose |
|---|---|
| `settings.json` | Frozen design, environment and input/producer hashes |
| `input_audit.json` | Exact cohort membership, feature schema, row-order and transformed-matrix fingerprints |
| `subset_refit_ari.csv` | 450 per-fit ARIs, seeds, ordered index fingerprints and fit diagnostics |
| `ari_summary.csv` | Distributions by split, sample size and K |
| `reference_diagnostics.csv` | The 15 new reference fits |
| `scaler_audit.csv` | Training-only centers and scales for all 93 distinct samples |
| `leakage_audit.json` | Primary holdout equality and measured cross-split overlap |
| `reconstructed_sample_audit.csv` | Independently reconstructed training/evaluation index checks |
| `computational_audit.json` | Separate numerical checks of indices, quantiles, ARIs and summaries |
| `old_new_comparison.csv` | Matched-size/address old/new pipeline comparisons |
| `ari_distributions.png` / `.svg` | Descriptive distribution figure |
| `figure_manifest.json` | Figure/table producer and input/output hashes |
| `completion.json` / `COMPLETE` | Full experiment completion and fitting-stage artifact hashes |
| `package_verification.json` | Final artifact checks, tests and preserved-original evidence |

The ignored `local_cache/` contains the float64 transformed matrix, split-index arrays and per-fit predictions. It is necessary for the separate numerical audit but is not included in the compact repository artifacts; regenerate it from verified inputs with the producer. Every large original input and earlier result is preserved.

The holdouts reuse the same cohort and overlap with one another. Each individual model excludes its own evaluation addresses. Cross-split comparisons also change references, preprocessing and training row order. Old/new comparisons change more than evaluation leakage. No table should be read as an independent-data validation, an optimal-K decision or a frozen manuscript claim.
