# ADAC validation results: weeks 0--3

This synthesis is an author-review research record, not a final manuscript claim. Week 0 journal and literature preparation is documented in `docs/adac_week0/`; its ten-paper review is focused rather than a systematic review. The ADAC review process is double-anonymous, and the publisher's AI-use and disclosure instructions require author review. Citation-to-claim checks and independent external statistical review remain outstanding.

## Leakage-free refits and matched Lloyd follow-up

Week 1 re-estimated K2--K6 references without each evaluation holdout and used a scaler fitted on the relevant model's training rows. For the original holdout, 30 K3 fits on 100k subsets gave mean ARI 0.6810 and range 0.1508--0.9512; 20 fits using 80% of the training pool gave mean 0.6758 and range 0.1943--0.9124. Two other holdout selections share observations with the first. See `docs/adac_week1/RESULTS.md` for all K values, audit details and comparison limitations.

The additional K3 Lloyd experiment reconstructed the same thirty 100k subsets and the same primary 50k holdout. Each subset used seeds 492--494 and ten initializations; preprocessing was refitted only on that subset. Lloyd holdout ARI against the independently refitted, train-only Lloyd reference ranged from 0.9760 to 0.9975. The mean within-subset seed-specific ARI range was 0.00113; the range of subset means was 0.01989. These are descriptive ranges with different sample counts, not variance components. ARI against the archived MiniBatch reference instead ranged from 0.9237 to 0.9669; the archived reference saw holdout features and is not an independent validation reference.

Paired fits on the same 100k subsets and same scaled data showed that Lloyd's training inertia was lower than MiniBatch's in all 90 comparisons; mean relative difference was -1.02%. On subset 25, the MiniBatch-to-Lloyd holdout ARI was approximately 0.165 and Lloyd training inertia was approximately 10.13% lower. The results favor an explanation involving the estimator or its optimization settings, but do not isolate update rules from stopping criteria, effective initialization or other computational differences. Do not interpret these comparisons as causal proof or assume the same result at other K values or training sizes. The 80% Lloyd condition has not been run. No separate low-ARI Lloyd group was observed, so no low/high Lloyd cluster-transition analysis is claimed. Full details and local-cache reproduction are in `docs/ADAC_K3_LLOYD_COMPARISON.md`.

## Week 2: Gaussian mixture models

The expanded Week 2 experiment evaluated K1--K10 across spherical, diagonal, tied and full covariance on three samples, with several regularization settings and additional conditional initialization checks. Several minimum-BIC solutions were at K10, the tested upper bound, and many selected components were near the covariance regularization floor. A large fraction of observations also occupy a lower-dimensional affine support. Consequently a BIC minimum is conditional on the chosen grid, regularization and density assumptions; it must not be presented as the number of true behavioural roles. Week 2 used a 15-feature representation after removing one exact redundant coordinate, whereas the Lloyd comparison retained all 16; these are distinct experiments. See `docs/adac_week2/RESULTS.md`.

## Week 3: bootstrap, prediction strength and estimator bridge

Three overlapping 100k samples each received 100 bootstrap repeats and 100 paired half splits for K2--K6. At K3, sample-specific mean cluster Jaccards ranged from 0.430 to 0.909. Mean paired prediction strength was 0.691, 0.703 and 0.706 across the three samples. The clusters and their IDs are sample-specific; 0.75 and 0.80 are heuristic interpretation benchmarks, not proof of validity. Bootstrap cluster overlap and prediction strength use different comparison populations and fit procedures. No K met the 0.80 benchmark for mean paired strength in all three samples. See `docs/adac_week3/PROTOCOL.md` and `RESULTS.md`.

To connect Week 3 to the Lloyd result, `scripts/adac_week3_lloyd_bridge.py` reconstructed the three exact Week 3 samples from their recorded seeds and verified sample hashes and reference cluster sizes. It refitted MiniBatch seed 492 and Lloyd seeds 492--494 on each *same* 100k sample using a *common* sample-fitted scaler. Training-row ARI between MiniBatch and Lloyd was 0.778--0.779 for sample 74110, 0.287 for 74111 and 0.928 for 74112. Lloyd training inertia was approximately 1.47%, 14.30% and 0.10% lower respectively. Sample 74111 is also the sample with low bootstrap cluster means; this correspondence is descriptive, not proof of why its bootstrap scores are low. Crucially, these bridge scores are in-sample: sample 74110, 74111 and 74112 contain 1,995, 2,036 and 2,001 addresses from the primary Week 1 holdout respectively. The bridge is **not** a held-out evaluation and is not a Lloyd bootstrap or prediction-strength result. Cluster-size verification alone does not establish exact equality of all reconstructed labels to historical labels.

The Week 3 network section formalizes address-label exchangeability within activity strata and independently recomputes the historical 300-test Holm adjustments. It does not run new network permutations. The 50k non-self sample comparison reported 1/12 supported months under activity stratification and 11/12 under unrestricted permutations; this must not be conflated with the earlier 200k-event network analysis or treated as causal evidence.

## Reproduction and status

Focused ADAC tests passed: 21 in the local system environment (scikit-learn 1.6.0). The separately pinned scikit-learn 1.8.0 environment lacks matplotlib, so `test_adac_week2` could not initially import there. All 21 tests then passed in a hybrid run with the system site-packages appended to the pinned environment's Python path; this is not a clean pinned-environment verification and emitted a pandas/bottleneck version warning. The scripts for the new numerical experiments were run with scikit-learn 1.8.0. These tests and the same-project audits are not an independent external statistical review. Data and local caches are not distributed; the existing results are compact aggregates.

The conditional optional combined validity index has not been implemented. Remaining submission steps include external statistical review, citation-to-claim checks, manuscript revision and visual integration, confirmation of declarations and double-anonymous submission files. No manuscript submission, public release, preprint or email was made.

## Key artifacts

- `results/adac/week3_lloyd_bridge/three_views.png`: distinct Week 3 bootstrap means, prediction-strength means, and in-sample estimator agreement.
- `results/adac/week3_lloyd_bridge/week3_sample_estimator_comparison.csv`: all nine matched-sample estimator fits and inertia.
- `results/adac/k3_lloyd_20261215/comparison_runs.csv`: all ninety matched-holdout Lloyd fits and corresponding MiniBatch agreement.
- `results/adac/k3_lloyd_20261215/k3_histograms.png`: same-bin Week 1 100k/80% histograms with individual points.
- `docs/adac_week0/`, `docs/adac_week1/`, `docs/adac_week2/`, `docs/adac_week3/`: detailed methods, results and audits.
