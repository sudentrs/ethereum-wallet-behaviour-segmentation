# Analysis records

`results/year_end_2022_full_cohort/` contains the retained cohort, pinned block
information and completed cohort-scan record.

`results/year_end_2022_count_cohort/` contains:

- `annual/`: annual K2–K6 fits, seed comparisons, profiles and feature holdouts.
- `network_comparison/`: the original 84-test network comparison.
- `monthly_k2_k6/`: frozen monthly models, persistence and return tables.
- `signals/`: daily time/frequency results and timing tests.
- `referee_extension/`: resampling, estimator, controlled-network, prediction,
  inactivity, candidate-population and block-timing analyses.

`results/manifest.json` indexes the retained files by their current paths and
hashes. The numerical files were copied without changing their bytes.

Recorded manifests describe the original completed runs. Their input paths and
producer hashes retain the run environment, which can differ from the current
repository layout. The original code is available in the preserved analysis
release `tcss-submission-2026-11-22-v2`. The current code uses `results/`.

Earlier experiments and intermediate manuscript generators are absent from the
current branch. Their committed records remain in Git history. The current
manuscripts are edited directly; analysis scripts do not regenerate their text.
