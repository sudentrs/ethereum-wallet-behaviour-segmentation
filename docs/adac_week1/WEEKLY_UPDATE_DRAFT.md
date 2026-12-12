# Week 1 supervisor update draft

Prepared 12 December 2026. Draft only; not sent.

Dear Professor Balcisoy,

We have completed the leakage-free subset-refit package. The original 50,000 evaluation addresses are excluded from both the new reference fits and the subset fits, including scaler estimation. We evaluated K2--K6 with 30 primary 100k refits and 20 primary 80% refits per K, plus 20 100k refits per K on each of two additional holdouts. In total, the run contains 450 subset fits and 15 references.

The earlier 100 saved ARIs reproduce exactly. With ten additional primary 100k repeats, however, K3's mean ARI is 0.6810 and its range is 0.1508--0.9512. For the leakage-free 80% condition, the mean is 0.6758 and the range is 0.1943--0.9124. Thus the previous 20-repeat preliminary summary understated the lower-tail variability observed in the expanded experiment.

On the two additional holdouts, K3 mean ARIs are 0.8057 and 0.7969. These are separate descriptive checks on the same cohort, not independent datasets. Changes in the fitted reference, scaling and training order limit attribution of differences between splits. Likewise, the old/new pipeline comparisons cannot isolate the effect of leakage removal alone.

The package includes the full repeat distributions, matched old/new tables, fit diagnostics and a separate computational audit of sampling indices, training-only quantiles and pair-count ARIs. Twelve focused code tests passed. This does not replace independent human statistical review, and the results have not been inserted into the manuscript as frozen claims.

The next author-review task is to assess the interpretation of the refit sensitivities. The next analytical stage is the GMM/BIC component and regularization diagnostics from Week 2; the original sixteen-feature representation is retained for the Week 1 comparisons.

Best regards,
Sena and Sude
