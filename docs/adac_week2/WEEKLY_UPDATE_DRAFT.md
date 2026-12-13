# Week 2 research update draft

Prepared 13 December 2026. Draft only; not sent.

The Week 2 GMM/BIC comparison is complete: 200 grid fits cover full and constrained covariance structures, K1-K10, three primary regularization settings and two further samples at the middle setting. Six additional fits check initialization sensitivity of the primary selected candidates. Every fit uses five initializations.

Primary finite-grid selections: regularization 1e-06: K8/full, BIC -2,695,049.0, archived-K3 training ARI 0.0461; regularization 1e-05: K10/full, BIC -2,395,742.2, archived-K3 training ARI 0.0731; regularization 0.0001: K10/full, BIC -1,981,459.3, archived-K3 training ARI 0.0770.

Agreement between the primary regularization-selected solutions on the common holdout ranges from 0.1834 to 0.3603. At the lowest regularization, repeating the selected K/covariance with different optimizer seeds gives pairwise ARIs of 0.2946-0.5262. The low agreement therefore cannot be attributed only to selecting different component counts.

The main caution is numerical interpretation. 4 stratum winners occur at the upper K boundary, and 31/48 selected components reach the declared covariance-floor flag. An additional support check found that 95.94% of cohort rows satisfy an affine relation among three direction ratios. Dropping the globally redundant feature therefore does not guarantee that every component has a well-supported full-dimensional covariance. The completed tables support an estimator/representation-sensitivity discussion rather than a claim that BIC identifies the true behavioural K.

The package includes held-out density scores on 20,000 common addresses excluded from all three training samples, archived and sample-fitted K3 agreement, component diagnostics and a separate computational audit. 18 focused code tests passed. These checks do not replace independent statistical review.

The next planned analysis is the Week 3 stability package: consolidate cluster-wise Jaccard and prediction strength, examine their distributional and sample sensitivity, and formalize the activity-stratified network permutation null. Responsibility remains with the author team; external statistical review is still required. The manuscript has not yet been rewritten with these results.
