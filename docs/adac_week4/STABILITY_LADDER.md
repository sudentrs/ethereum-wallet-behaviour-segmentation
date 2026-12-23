# Stability ladder

**Suggested caption.** Agreement of the Ethereum K3 segmentation under four classes of perturbation. Panel A reports ARI. Each point is a seed-pair comparison, held-out subset refit, feature-family removal or matched estimator comparison. Horizontal spans show observed minima and maxima. Panel B reports cluster-wise bootstrap Jaccard. Each point there is one sample-specific cluster mean over 100 draws. Matching links the reference clusters within a sample, while Jaccard scores recovery of each method's own reference. The panels summarize distinct experiments and reference partitions.

| Figure row | Comparison population and reference |
| --- | --- |
| Annual seed pairs | Three pairwise comparisons on the same fitted full-cohort rows. |
| 100k and 80% MiniBatch subsets | Thirty and twenty subset refits respectively, all scored on the original excluded 50,000 addresses against the train-only MiniBatch reference. |
| 100k Lloyd subsets | Ninety fits on the same thirty 100k subsets at three seeds, scored on the original excluded 50,000 addresses against the train-only Lloyd reference. |
| Feature-family removal | Three archival refits on the full cohort, scored against the original full-feature K3 assignments on common fitted rows. |
| MiniBatch versus Lloyd | Ninety paired comparisons on the original excluded 50,000 addresses. Both methods share the training subset, fitted scaling and nominal seed in each comparison. |
| Bootstrap Jaccard | Three reference clusters in each of three overlapping 100k samples per method. Unique addresses appearing in a draw enter overlap scoring. The MiniBatch column comes from the matched Week 3 archive. |

Prediction strength and GMM/BIC remain in their own results tables. The plot is a descriptive ordering of checks. The spans reflect the recorded runs and have no confidence-interval interpretation. Rebuild it with `python scripts/plot_adac_week4_ladder.py` from the repository root.
