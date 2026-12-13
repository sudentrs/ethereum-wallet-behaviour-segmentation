# Week 2: GMM model selection and numerical sensitivity

Design written on 13 December 2026, before the new fits. This extends the already inspected 7 December exploratory results; it is not a preregistration. Existing manuscript files and previous results remain separate.

## Required output

Fit Gaussian mixtures to 100,000 addresses with full and constrained covariances, report the K-by-covariance BIC table, identify the minimum-BIC candidate within the declared grid, and calculate its ARI with the archived annual K3 on exactly the same addresses. No selection is forced to K3.

## Frozen grid

- Primary training sample: 100,000 addresses, NumPy generator seed 74110, retaining the original exploratory sample selection and order.
- K = 1 through 10. K1 is a single-density baseline; the upper bound extends the earlier K2-K6 grid. A minimum at K10 will be explicitly reported as a boundary result, not an interior optimum. Further expansion is a separate analysis, not silently added after inspecting results.
- Covariance families: spherical, diagonal, tied full, and component-specific full. These correspond structurally to mclust VII, VVI, EEE and VVV; this is not the complete fourteen-model mclust family and does not imply identical estimators or initialization.
- Primary covariance regularization: 1e-6, 1e-5 and 1e-4, ranked separately. This gives 120 grid fits.
- Two further 100,000-address samples, seeds 74111 and 74112: the same K/covariance grid at 1e-5 only, giving 80 fits. This limited sample check does not test the sample-by-regularization interaction.
- Every grid fit: scikit-learn 1.8.0 GaussianMixture, five initializations, init_params=kmeans, random_state=492, max_iter=300, tol=1e-3, float64, three numerical threads. Five starts increase the earlier three-start search but do not guarantee the global likelihood optimum.
- For each primary regularization's winning K/covariance, two additional five-start fits with seeds 493 and 494, for six conditional initialization checks. These do not rerun the entire ranking grid under every optimizer seed. If no converged finite candidate exists in a stratum, record that failure rather than selecting one.

The expected workload is 200 grid fits and up to six conditional initialization fits. A failed fit is retained as a failed row. The minimum among converged finite candidates and the minimum among all finite candidates are both recorded. Diagnostic flags do not silently remove a candidate. Comparisons remain conditional on the finite grid, transformation and Gaussian family.

## Inputs, preprocessing and comparisons

Reuse the verified Week 1 float64 transformed matrix only after checking its SHA-256, original feature and cohort hashes, feature schema and membership audit. Feature row order is retained. Archived K3 labels must match their SHA-256 in the annual artifact manifest and that manifest's feature hash/schema. Cohort membership order is not label order.

The sixteen-coordinate representation contains the exact linear relation `in_active_day_ratio - out_active_day_ratio = in_out_day_balance`. Remove `in_out_day_balance` before all new GMM fits; record sample numerical ranks before/after removal and the relation residual. This does not assert that individual mixture components have nonsingular empirical support or that the other features follow a continuous Gaussian distribution.

Each training sample has its own RobustScaler fitted exclusively on its 100,000 rows. The transformed sample and evaluation matrices, scaler parameters, indices and model parameters are retained locally. Scaling and the fifteen-coordinate representation are fixed within each ranking stratum; BIC values from different regularization settings or fitted scalings are not pooled into a single optimum.

A common 20,000-address evaluation set is drawn with seed 84200 from the complement of the union of all three training samples. Thus every fit and scaler excludes the evaluation addresses. This is same-cohort held-out density assessment, not external validation. The training samples may overlap; overlaps are measured. Holdout scores are diagnostic and are not used to choose the BIC winner. With 200 scores inspected, the holdout cannot subsequently be presented as an untouched final test set.

ARI is recorded on training and evaluation addresses against (a) the hash-verified archived annual K3 (sixteen original features; descriptive comparison, not ground truth or leakage-free validation of the archived model) and (b) a new K3 MiniBatchKMeans trained on the same fifteen-feature sample and train-only scaler (n_init=10, seed492, batch8192, max_iter200). These comparators answer different questions and remain separately labelled.

## Diagnostics and verification

For every successful fit retain BIC, log likelihood, held-out mean log likelihood, convergence, iterations, warnings, component weights, soft effective counts, hard train/evaluation counts, covariance eigenvalues and condition numbers. Flag minimum eigenvalue <= 1.05 times reg_covar, hard-empty components, effective count below 20 and condition number above 1e8. These thresholds are numerical review flags, not proofs of component validity or automatic selection exclusions.

Compute BIC as `-2 * sum(training log density) + p * log(n)`, with explicit parameter counts, and compare to scikit-learn's returned BIC. Lower is better under this convention. Do not infer a true behavioural K from a regularized Gaussian density approximation.

A separate verifier reconstructs sampling indices, train/evaluation separation, scaler quantiles, mixture log densities directly from saved means/covariances/weights, BIC, ARIs, covariance diagnostics and winner selection. Focused synthetic tests cover covariance-family parameter counts, likelihood calculation and leakage rejection. This is a computational cross-check within the same project, not an independent external statistical review.

## Documentation sources

- [scikit-learn 1.8 GaussianMixture API](https://scikit-learn.org/1.8/modules/generated/sklearn.mixture.GaussianMixture.html): covariance definitions, regularization, multi-start fitting and lower-is-better BIC.
- [mclust covariance names](https://mclust-org.github.io/mclust/reference/mclustModelNames.html): scope of the covariance family comparison.

Both official pages were consulted on 13 December 2026. The implemented version remains 1.8.0 regardless of the current stable documentation.
