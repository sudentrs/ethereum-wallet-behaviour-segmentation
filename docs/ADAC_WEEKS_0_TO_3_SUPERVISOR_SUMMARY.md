# Validation findings through Week 3

## Main observation

Different checks give different answers about the same candidate segmentation. Across 30 matched 100k subsets, K3 Lloyd fits have held-out ARI 0.976--0.998 against a train-only Lloyd reference. The corresponding earlier MiniBatch refits show substantially wider variation against their own train-only MiniBatch reference. Both references differ, so their scores should not be interpreted as direct label agreement. A separate paired-label check on the same subset, scaler and held-out addresses also found cases of substantial disagreement. Lloyd's objective was lower in all 90 matched comparisons, which supports investigating optimization settings; it does not establish semantic correctness.

## Further evidence

- The Week 2 GMM/BIC comparison is sensitive to regularization and model specification. Several selected models were at the upper K boundary and included components near the covariance floor. The BIC minima do not establish a true number of wallet roles.
- Week 3's three MiniBatch samples gave different K3 bootstrap recovery patterns. Mean paired prediction strength for K3 was 0.691--0.706, highest among K2--K6 in all three samples, but below the provisional 0.80 benchmark. The metrics answer different questions, and samples are not independent datasets.
- An exploratory comparison on the three exact Week 3 training samples found in-sample MiniBatch--Lloyd ARI approximately 0.778, 0.287 and 0.928. The weakest agreement occurs in the sample with weak MiniBatch bootstrap cluster means. This is an association worth testing, not proof that optimizer differences caused the bootstrap result. This comparison includes addresses that occur in the separate Week 1 holdout and is not held-out validation.
- The historical network analysis supports a different conclusion under unrestricted versus activity-stratified label permutations; the conditional null and its exchangeability assumption are now documented. The Week 3 network summary recalculates the archived multiplicity correction rather than running new permutations.

## Questions for discussion

1. Should the paper focus on how algorithmic optimization changes the apparent stability of a fixed representation, with the existing network and temporal analyses as supporting application evidence?
2. Should the stronger next check repeat bootstrap and prediction strength using Lloyd, and assess additional holdouts and the 80% training condition?
3. How should we present GMM results with lower-dimensional support and regularization-floor components without overstating BIC-selected K?

Detailed results, settings and caveats: `docs/ADAC_WEEKS_0_TO_3_SYNTHESIS.md`. All analyses are same-cohort, and an independent statistical review remains outstanding. No manuscript, email or preprint has been submitted.
