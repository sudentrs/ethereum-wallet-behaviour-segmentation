# Reproducing the paper analyses

Run commands from the repository root with Python 3.12.3. Install the recorded
environment with `python -m pip install -r requirements.txt`.

## Inputs

The source data are [ERC-20 Trading 2022](https://doi.org/10.7910/DVN/5P82QC).
The published cohort membership is
`results/year_end_2022_full_cohort/cohort_members.csv.gz`.

Full analysis requires the twelve prepared monthly wallet-day files
`wallet_daily_clean_202201.csv` through `wallet_daily_clean_202212.csv`, the
monthly transfer TSVs, and the supplied candidate-wallet feature table
`data/processed/wallet_kmeans6_expanded_daily_features.csv`. Use your local
paths for the external data. The run manifests record the source hashes.
Preparation utilities are under `src/data_preparation/` and `src/features/`.

## Annual models

```bash
python scripts/filter_year_end_count_features.py --cohort results/year_end_2022_full_cohort/cohort_members.csv.gz --features data/processed/wallet_kmeans6_expanded_daily_features.csv --output data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv --manifest data/interim/year_end_2022_count_cohort/cohort_feature_manifest_reproduced.json
python scripts/scale_year_end_count_features.py --input data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv --matrix-output data/interim/year_end_2022_count_cohort/wallet_count_activity_scaled.npy --stats-output data/interim/year_end_2022_count_cohort/scaling_stats_reproduced.csv --manifest data/interim/year_end_2022_count_cohort/scaling_manifest_reproduced.json
python scripts/fit_year_end_annual_models.py --matrix data/interim/year_end_2022_count_cohort/wallet_count_activity_scaled.npy --wallet-source data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv --out-dir data/interim/year_end_2022_count_cohort/annual_fits_reproduced --k-values 2,3,4,5,6 --seeds 492,493,494 --threads 4
python scripts/run_year_end_k3_feature_holdouts.py --matrix data/interim/year_end_2022_count_cohort/wallet_count_activity_scaled.npy --features data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv --reference-labels data/interim/year_end_2022_count_cohort/annual_fits_reproduced/k3_seed492_labels.npy --out-dir results/year_end_2022_count_cohort/annual/holdouts_matched
```

Use a fresh output directory for a new fit. The published annual reproduction
audit records runtime-dependent differences in two of the fifteen label arrays.
All seed-492 reference arrays matched the recorded inputs. Retain the original
result tables when reviewing the paper's reported values.

## Monthly states and network comparison

```bash
python scripts/run_monthly_count_validation.py --data-dir "tsv and wallet daily/wallet daily clean" --cohort results/year_end_2022_full_cohort/cohort_members.csv.gz --out-dir data/interim/year_end_2022_monthly_k3_validated_ordered --k-values 2,3,4,5,6 --permutations 999 --seed 492 --sample-per-month 20000
python scripts/run_year_end_network_comparison.py --raw-root "tsv and wallet daily/tsv" --wallet-source data/interim/year_end_2022_count_cohort/wallet_count_activity_features.csv --fit-dir data/interim/year_end_2022_count_cohort/annual_fits_reproduced --out-dir results/year_end_2022_count_cohort/network_comparison --sample-edges 200000 --permutations 9999 --seed 492
python -m scripts.finalize_year_end_validation --monthly-dir data/interim/year_end_2022_monthly_k3_validated_ordered
```

Monthly models fit on January–June and evaluate July–December. The 20 return
tests form their own Holm family. The original network comparison has 84 tests
and 9,999 permutations. This network analysis is separate from the later
activity-stratified comparison below.

## Daily signals and additional comparisons

```bash
python scripts/run_year_end_signal_validation.py
python -m scripts.run_referee_robustness annual
python -m scripts.run_referee_robustness population --replicates 20
python -m scripts.run_referee_robustness participation
python -m scripts.run_referee_robustness spectral
python -m scripts.run_referee_network
python -m scripts.audit_candidate_universe
```

These stages use the prepared annual, monthly and signal caches. The 216
additional network tests and 84 original tests also receive a joint 300-test
Holm correction. The participation task uses January–March state-model fitting,
January–May supervised pairs and July–November evaluation pairs. Timing controls
include daily and 7/30-day block permutations. Parameters and output hashes are
recorded in the corresponding stage manifests.

## Verification

```bash
python -m unittest discover -s tests -v
python -m scripts.verify_paper
```

The tests exercise sampling, state transitions, randomization and numerical
helpers using small constructed inputs. The paper check verifies the frozen
files and reconciles the reported analysis families without requiring the raw
transfer data. See `ANALYSIS_RECORDS.md` for the preserved run provenance.

Compile the manuscripts separately with XeLaTeX or Tectonic. Their text is not
regenerated by the analysis commands.
