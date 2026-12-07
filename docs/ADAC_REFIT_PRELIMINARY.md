# ADAC leakage-free subset refit: preliminary run

This is a new exploratory analysis, not a replacement for the manuscript's previous 80% refit experiment. The reference is trained on all non-evaluation addresses; the 20 independent subsets contain 100,000 of those addresses. The same 50,000 addresses are excluded from both model fitting and scaler fitting. Every subset and the reference have independently fitted robust scalers. MiniBatchKMeans uses optimizer seed 492; sampling seeds are listed in the output table. Comparisons use ARI on the held-out addresses.

The candidate feature CSV has 2,508,997 unique wallets and matches the published cohort membership, although row orders differ. Its SHA-256 matches the historical annual-fit manifest. Legacy cluster labels are excluded. Feature transformations follow the original annual pipeline for nonnegative inputs.

| K | Mean ARI | Minimum | Maximum | Replicates |
|---|---:|---:|---:|---:|
| 2 | 0.6425 | -0.0200 | 0.9308 | 20 |
| 3 | 0.7175 | 0.5645 | 0.9512 | 20 |
| 4 | 0.4737 | 0.2442 | 0.9036 | 20 |
| 5 | 0.5311 | 0.3259 | 0.8853 | 20 |
| 6 | 0.5971 | 0.3485 | 0.8321 | 20 |

These are descriptive sensitivities under one split, one optimizer seed, fixed model settings, and 100k subsets. They combine changes in training sample and fitted scaling; they do not isolate those effects. They cannot be directly compared to the old 80% subset results or establish an optimal K. This run used scikit-learn 1.6.0, whereas the archived annual fit used 1.8.0. Repeat in the pinned environment, add independent evaluation splits, and independently audit before use in the paper. This run does not satisfy the separate GMM/BIC, bootstrap cluster-wise Jaccard or prediction strength requirements.

Run from the project root with the verified local features file, and a fresh output directory:

```text
python scripts/adac_leakage_free_refit.py --features PATH_TO_FEATURES.csv --cohort results/year_end_2022_full_cohort/cohort_members.csv.gz --out PATH_TO_NEW_OUTPUT --evaluation-size 50000 --subset-size 100000 --replicates 20 --ks 2,3,4,5,6
```

The settings and all replicate results are in `results/adac/leakage_free_refit_100k/`. Split indices are generated locally from the recorded seed and feature-row order and are not distributed. Do not submit or release without author approval.
