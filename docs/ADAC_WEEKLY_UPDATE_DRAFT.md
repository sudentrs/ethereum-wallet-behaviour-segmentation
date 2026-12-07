# Weekly update draft for supervisor

Dear Professor Balcisoy,

We verified the year-end cohort membership and reproduced the leakage-free subset-refit experiment under scikit-learn 1.8.0. The evaluation addresses were excluded from both the reference and subset fits, and each fit used its own training-only robust scaler. Results were identical at the recorded precision to our initial run under scikit-learn 1.6.0. These 100k-subset results are not directly comparable to the previous 80% subset experiment.

We evaluated K2--K6 Gaussian mixtures on a 100k sample, with spherical, diagonal, tied and full covariance. The original 16 features have a linear dependency, so the initial full-covariance BIC ranking requires caution. After removing the redundant feature, the lowest BIC among the candidate models was K5/full with covariance regularization 1e-6 and K6/full with 1e-4. Their ARI against the archived annual K3 was 0.059 and 0.141 respectively. We regard this as preliminary sensitivity evidence, not confirmation of a true K. Further checks of component degeneracy, stability across samples and regularization, and predictive performance remain necessary.

We also ran 100 bootstrap cluster-wise Jaccard and 100 prediction-strength splits for K2--K6 on the 100k sample. At K3, mean cluster-wise Jaccards were 0.760, 0.819 and 0.877, while mean prediction strength was 0.693. These test different perturbations and neither establishes semantic validity. Full tables, settings and code are in the repository.

We have prepared a preliminary literature matrix and core BibTeX, and checked the journal's double-anonymous and manuscript-format instructions. Next we will independently audit the implementation and mixture diagnostics, complete the ADAC literature review, formalize the network null and develop the manuscript and figures. We would appreciate your feedback on the proposed validation design and interpretation of the mixture-model sensitivity.

Best regards,
Sena and Sude
