# Input data

The source dataset is [ERC-20 Trading 2022](https://doi.org/10.7910/DVN/5P82QC).
Raw monthly transfer files and large derived feature/model matrices remain
outside Git. Their recorded hashes are in the analysis manifests.

The frozen year-end membership is included at
`results/year_end_2022_full_cohort/cohort_members.csv.gz`.

The analysis programs accept monthly transfer files, prepared wallet-day
count tables and the candidate-wallet feature table described in
`docs/REPRODUCE_CURRENT_VALIDATION.md`. Utilities under `src/data_preparation/`
and `src/features/` document preparation of the supplied derived tables.
Preparation of those tables and the cohort-conditioned analyses are distinct
steps; preserve the input hashes when reproducing the reported results.
