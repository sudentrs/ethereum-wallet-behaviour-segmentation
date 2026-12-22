# Week 3 | Stability and network evidence

Three 100,000-address samples were analysed using 100 bootstrap resamples and 100 half splits per sample and K. The samples come from the same cohort and share some addresses. The [protocol](PROTOCOL.md) describes scaling, fit settings, matching and the network null.

## Cluster-wise recovery at K3

| Sample | Cluster | Reference size | Mean | 5th percentile | Below 0.60 | At least 0.75 |
| --- | --- | --- | --- | --- | --- | --- |
| 74110 | 0 | 27711 | 0.760 | 0.486 | 8/100 | 63/100 |
| 74110 | 1 | 7299 | 0.819 | 0.452 | 13/100 | 76/100 |
| 74110 | 2 | 64990 | 0.877 | 0.692 | 5/100 | 94/100 |
| 74111 | 0 | 35257 | 0.476 | 0.453 | 98/100 | 1/100 |
| 74111 | 1 | 17219 | 0.643 | 0.326 | 29/100 | 24/100 |
| 74111 | 2 | 47524 | 0.430 | 0.356 | 100/100 | 0/100 |
| 74112 | 0 | 72338 | 0.909 | 0.604 | 5/100 | 91/100 |
| 74112 | 1 | 7586 | 0.845 | 0.523 | 9/100 | 77/100 |
| 74112 | 2 | 20076 | 0.810 | 0.241 | 10/100 | 79/100 |

6/9 sample-specific K3 cluster means meet the 0.75 benchmark. The lowest cluster mean in each sample is 0.760 (sample 74110), 0.430 (sample 74111), 0.810 (sample 74112). The lower tails and repeat counts show how often individual clusters fall below the descriptive benchmarks. Cluster IDs are local to each fit.

## Prediction strength across K2–K6

| Sample | K | Mean paired score | 5th percentile | 95th percentile | Pairs at least 0.80 |
| --- | --- | --- | --- | --- | --- |
| 74110 | 2 | 0.668 | 0.535 | 0.914 | 11/100 |
| 74110 | 3 | 0.691 | 0.511 | 0.891 | 21/100 |
| 74110 | 4 | 0.581 | 0.441 | 0.783 | 5/100 |
| 74110 | 5 | 0.485 | 0.340 | 0.720 | 1/100 |
| 74110 | 6 | 0.416 | 0.299 | 0.622 | 0/100 |
| 74111 | 2 | 0.664 | 0.548 | 0.883 | 11/100 |
| 74111 | 3 | 0.703 | 0.487 | 0.895 | 22/100 |
| 74111 | 4 | 0.580 | 0.432 | 0.826 | 6/100 |
| 74111 | 5 | 0.470 | 0.346 | 0.713 | 1/100 |
| 74111 | 6 | 0.420 | 0.296 | 0.672 | 0/100 |
| 74112 | 2 | 0.694 | 0.540 | 0.902 | 21/100 |
| 74112 | 3 | 0.706 | 0.501 | 0.937 | 26/100 |
| 74112 | 4 | 0.568 | 0.434 | 0.791 | 4/100 |
| 74112 | 5 | 0.476 | 0.350 | 0.772 | 2/100 |
| 74112 | 6 | 0.401 | 0.298 | 0.593 | 0/100 |

K3 has the highest mean in all three samples, with scores of 0.691–0.706. No tested sample/K combination reaches the 0.80 mean paired prediction-strength benchmark. Bootstrap overlap follows a full-sample reference cluster, while prediction strength evaluates the weakest independently fitted test cluster under a half-sample training model. These measures answer different questions about recovery and transfer.

## Network association under the archived null

| Null | Mean excess (percentage points) | Months with Holm p < 0.05 |
| --- | --- | --- |
| activity stratified | -0.88 | 1/12 |
| unrestricted | +8.90 | 11/12 |

The archived non-self event comparison uses the same monthly samples for both nulls. Recalculation verified Holm adjustment across the 300 published test rows and recovered the monthly excess values. Support attenuates after activity stratification. The conditional interpretation rests on address-label exchangeability within the logarithmic bins.

## Reproduction checks

The primary rerun was matched row by row to the archived bootstrap and forward split tables. Maximum absolute differences were 0 for Jaccard and 0 for forward prediction strength. Reverse scores and the two additional samples extend the earlier analysis. The full cluster-level table covers every K.

![Prediction strength by sample](../../results/adac/week3_stability/prediction_strength.png)

![Archived monthly network comparison](../../results/adac/week3_stability/network_archived_comparison.png)
