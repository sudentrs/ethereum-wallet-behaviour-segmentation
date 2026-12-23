# Week 3: matched Lloyd and MiniBatch stability

## Design

All three archived Week 3 100,000-address samples, K2--K6 and 100 repetitions per sample and K were reproduced using Lloyd K-means with `n_init=10`, `max_iter=300` and seed 492. All sixteen original features and train-specific robust scaling were retained. Each bootstrap draw and two-way half-split was reconstructed using the original code's RNG sequence; resulting draw hashes were saved and reconstructed. The archived Week 3 table does not itself contain individual draw hashes, so exact matching relies on the recorded source, seeds, matrix, NumPy RNG behavior and checks of selected archived scores. Each sample-index hash matched the archived Week 3 setting.

Prediction strength is the paired mean of forward and reverse scores. The table reports means over the same 100 matched splits; it is descriptive, not an independent-sample confidence interval.

| Sample | K | MiniBatch | Lloyd | Mean paired difference |
|---:|---:|---:|---:|---:|
| 74110 | 2 | 0.6675 | 0.9326 | 0.2651 |
| 74110 | 3 | 0.6912 | 0.9570 | 0.2659 |
| 74110 | 4 | 0.5807 | 0.9474 | 0.3667 |
| 74110 | 5 | 0.4850 | 0.9394 | 0.4544 |
| 74110 | 6 | 0.4165 | 0.9015 | 0.4850 |
| 74111 | 2 | 0.6637 | 0.9393 | 0.2756 |
| 74111 | 3 | 0.7028 | 0.9626 | 0.2598 |
| 74111 | 4 | 0.5800 | 0.9497 | 0.3696 |
| 74111 | 5 | 0.4702 | 0.9426 | 0.4724 |
| 74111 | 6 | 0.4203 | 0.9064 | 0.4861 |
| 74112 | 2 | 0.6943 | 0.9376 | 0.2433 |
| 74112 | 3 | 0.7057 | 0.9609 | 0.2553 |
| 74112 | 4 | 0.5685 | 0.9545 | 0.3860 |
| 74112 | 5 | 0.4757 | 0.9498 | 0.4741 |
| 74112 | 6 | 0.4005 | 0.9142 | 0.5137 |

For K3, Lloyd's paired score was higher on 97/100, 100/100 and 97/100 matched splits in samples 74110, 74111 and 74112, respectively. All 300 Lloyd K3 scores met the illustrative 0.80 benchmark, compared with 21, 22 and 26 MiniBatch scores in those samples. These overlapping splits reuse observations; counts are descriptive, not independent hypothesis tests. A score above the benchmark does not establish semantic validity or select a unique K.

## Cluster-wise bootstrap

For K3, mean MiniBatch cluster Jaccards by sample were 0.760/0.819/0.877 (74110), 0.476/0.643/0.430 (74111) and 0.909/0.845/0.810 (74112). The corresponding Lloyd cluster means, after matching each sample's two reference partitions by maximum overlap, were 0.991/0.984/0.996, 0.995/0.987/0.986 and 0.996/0.985/0.990. Each point summarizes 100 paired bootstrap draws. All sample/K/cluster results are in `results/adac/week3_lloyd_matched/all_paired_jaccard.csv` and `all_paired_summary.csv`.

Matching is not identity: MiniBatch-versus-Lloyd reference ARI at K3 was 0.7784, 0.2866 and 0.9284 on samples 74110, 74111 and 74112. In particular, low reference agreement on sample 74111 means the matched clusters should not be assumed to have the same membership or semantic role. The two Jaccards each describe recovery of that algorithm's own reference cluster.

## Interpretation and limits

On these fixed samples, features and perturbations, Lloyd exhibits substantially greater reproducibility under both metrics than the archived MiniBatch settings. This strengthens the case that algorithm and fitting procedure materially affect the earlier stability results. It does **not** isolate which difference causes the gap: the estimators have different update rules, convergence behavior and computational budgets, and `n_init=10` does not make their search procedures equivalent. High stability is not proof of behavioural meaning, truth or out-of-year generalization. The samples overlap and come from the same activity-selected cohort and year; the comparisons do not constitute external replications. This analysis holds random_state at 492 and does not measure seed sensitivity within this Week 3 design.

All 4,500 Lloyd bootstrap/half models and 15 sample-wide references completed. No per-fit iteration counts or centers were retained by the producer; sampled audits include iteration counts but cannot establish convergence or global optimality for all fits. An independent human statistical review remains needed.

## Checks and artifacts

Sample index hashes matched the archived settings. All new bootstrap/split hashes were reconstructed. Separate score audits refit replicate 0 at K2, K3 and K6 for each sample and both algorithms, then recomputed Jaccard using explicit sets and prediction strength using pair counts; all comparisons agreed within 1e-12. This is an internal computational cross-check, not independent external peer review. Four focused tests passed for draw order, reference matching, seeded Lloyd fitting and undefined-score handling.

The comparison figure is `results/adac/week3_lloyd_matched/week3_lloyd_comparison.png` (PDF also supplied). Per-run scores, mapped bootstrap pairs, reference overlaps, complete settings and audit logs are in the same result directory. `manifest.json` hashes the packaged tables and scripts; the subsequently generated figure is tracked separately by Git. No wallet-level features or identifiers are included. The producer runtime used Python 3.11.5, NumPy 1.26.4, pandas 2.3.1, SciPy 1.13.1 and scikit-learn 1.8.0; the previous Week 1 documented environment used Python 3.12.3, so bitwise cross-environment identity is not claimed.

No manuscript, preprint, release or email was submitted.
