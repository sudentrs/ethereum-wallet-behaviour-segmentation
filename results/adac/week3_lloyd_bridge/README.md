# Week 3 estimator bridge

Reconstructed the three Week 3 100k samples, verified their index hashes and MiniBatch reference cluster sizes, and compared their MiniBatch and Lloyd K3 labels on the same training rows with the same fitted scaler. This is an in-sample diagnostic, not a held-out validation or a Lloyd bootstrap/prediction-strength experiment. Samples overlap each other and the Week 1 primary holdout. The reference-size check is not a complete verification of reference labels.
