# Week 1 results: leakage-free subset refits

Analysis date: 12 December 2026. These results are for author review and are not automatically substituted into the manuscript. The full design and reproduction commands are in [PROTOCOL.md](PROTOCOL.md).

## What was completed

The original 50,000 evaluation row indices were retained and checked for exact equality with the archive. Neither the new full non-evaluation reference nor its subset fits used those rows for model fitting or scaler fitting. Two additional randomly drawn 50k holdouts were evaluated separately. The grid contains 450 subset fits and 15 reference fits across K2--K6. Every distinct training sample has its own scaler: 93 training/scaling sets in total.

The input table contains 2,508,997 unique cohort addresses. Address membership matches the published cohort, while the feature table's original row order is preserved. Counts and ratios retain the same transformation convention as the earlier pinned refit; no archived cluster labels enter the new fitting/scoring pipeline.

## Original 50k holdout

ARI compares subset-model predictions with the newly fitted reference of the same K on the same evaluation rows. The 100k condition has 30 repeats per K; the 80% condition has 20 and uses 1,967,197 training addresses per repeat.

| K | 100k mean | 100k minimum--maximum | 80% mean | 80% minimum--maximum |
|---|---:|---|---:|---|
| 2 | 0.6648 | -0.0200--0.9826 | 0.5669 | 0.0106--0.9796 |
| 3 | 0.6810 | 0.1508--0.9512 | 0.6758 | 0.1943--0.9124 |
| 4 | 0.4816 | 0.2361--0.9036 | 0.4926 | 0.2814--0.8954 |
| 5 | 0.5408 | 0.3259--0.8853 | 0.6328 | 0.3272--0.9150 |
| 6 | 0.5912 | 0.3451--0.9073 | 0.6160 | 0.3800--0.8465 |

[The full summary table](../../results/adac/week1_leakage_free_20261212/ari_summary.csv) also includes standard deviation, median and empirical 5th/95th percentiles. These percentiles describe the repeat distribution; they are not confidence intervals.

The earlier 20 primary 100k repeats are unchanged: all 100 matching K2--K6 ARIs agree exactly at the saved CSV precision. K3's earlier mean 0.7175 and minimum 0.5645 therefore remain correct for that earlier subset of runs. Adding ten further repeats, with seeds specified before this run, lowers the 30-repeat mean to 0.6810 and exposes a minimum of 0.1508 (replicate 25, sampling seed 80517). That low-agreement K3 fit has 7,266 training observations and 3,581 evaluation observations in its smallest cluster; its low ARI is not an empty-cluster artifact.

The experiment grid was specified in the producer before fitting this run. It was not a prospectively preregistered study, and the extension was developed after seeing the earlier preliminary results.

## Additional holdouts

| Holdout permutation seed | K3 100k repeats | Mean ARI | Minimum--maximum |
|---|---:|---:|---|
| 70492, original | 30 | 0.6810 | 0.1508--0.9512 |
| 70493 | 20 | 0.8057 | 0.1991--0.9818 |
| 70494 | 20 | 0.7969 | 0.2780--0.9500 |

Do not pool these as independent observations. The evaluation sets share 1,008, 1,004 and 1,009 addresses across their respective pairs. Each split's fitted reference changes with its training rows, scaler and input order. A fixed optimizer seed does not remove row-order effects in mini-batch optimization. These comparisons show sensitivity under changed splits and training procedures, not pure uncertainty from evaluation sampling or external-dataset replication.

## Earlier manuscript versus the new pipeline

| K3 condition | Earlier manuscript mean ARI | New leakage-free mean ARI | Repeats in each pipeline |
|---|---:|---:|---:|
| 100k training | 0.8099 | 0.6810 | 30 |
| 80% training | 0.8609 | 0.6758 | 20 |

The original training-address samples and holdout are matched at each training size. Nevertheless, the reference, scaler fitting and numerical representation differ: the old pipeline retained a full-cohort float32 scaled matrix and an annual reference that had seen the evaluation features; the new pipeline uses train-only scalers and newly fitted references on float64 transformed inputs. These are whole-pipeline comparisons, so the change in mean is not an estimate of the isolated causal effect of leakage removal. [All K2--K6 old/new comparisons](../../results/adac/week1_leakage_free_20261212/old_new_comparison.csv) are retained.

## Distribution figure

![ARI repeat distributions for the original holdout and additional holdouts](../../results/adac/week1_leakage_free_20261212/ari_distributions.png)

Each dot is a fit. Boxes show quartiles and medians; whiskers follow the standard 1.5-IQR convention. Every fit remains visible as a dot, including observations beyond the whiskers. The line at zero is a scale reference, not a validity cutoff. The three holdouts have different repeat counts as listed above.

## Verification and interpretation

The computational audit reconstructs all sampling indices from recorded seeds, verifies index hashes and training/evaluation disjointness, recomputes scaler parameters directly from training-only quantiles, recomputes all 450 ARIs with an integer pair-count implementation independent of `sklearn.metrics`, and checks the summary tables. See [the audit record](../../results/adac/week1_leakage_free_20261212/computational_audit.json) for the observed numerical tolerances and completion status.

Twelve focused ADAC tests passed, including rejection of overlap and duplicate/mismatched indices, a training-only scaling example with an extreme holdout, cross-chunk address-duplication detection, preservation of feature row order, and a hand-calculated negative-ARI case. Fit diagnostics and per-repeat evaluation-cluster sizes are retained for review.

The substantive conclusion is training/pipeline sensitivity. Strong agreement in some repeats coexists with pronounced disagreement in others. Larger training samples do not, in this design, guarantee higher agreement with the chosen reference. These results neither prove a unique K nor establish the behavioural meaning or long-term generalization of the groups. The optimizer configuration is fixed and the features remain the original sixteen-coordinate representation. Independent human statistical review remains outstanding; the separate numerical verifier was written and run by the same assistant.
