# Week 2 results: GMM selection, agreement and sensitivity

Run date: 13 December 2026. These are new same-cohort analyses for author review, not frozen manuscript claims. The [protocol](PROTOCOL.md) was written before these fits but after the earlier exploratory findings.

The primary seed-74110 training sample is the same sample used on 7 December. Its reruns extend the initialization count, K range and regularization grid; they are not independent replication of the earlier sample. The two further training samples, common excluded evaluation set and detailed component checks provide additional same-cohort sensitivity evidence.

## Selected models within each declared grid

| Sample | Regularization | Selected K | Covariance | BIC | ARI vs archived K3: training | ARI vs archived K3: held out | Held-out mean log density | Components at covariance floor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1e-06 | 8 | full | -2,695,049.0 | 0.0461 | 0.0430 | 13.4297 | 6 |
| 0 | 1e-05 | 10 | full | -2,395,742.2 | 0.0731 | 0.0758 | 11.9233 | 7 |
| 0 | 0.0001 | 10 | full | -1,981,459.3 | 0.0770 | 0.0793 | 9.9195 | 4 |
| 1 | 1e-05 | 10 | full | -2,376,761.8 | 0.0745 | 0.0759 | 11.8170 | 7 |
| 2 | 1e-05 | 10 | full | -2,402,812.4 | 0.0679 | 0.0683 | 11.9318 | 7 |

The primary choices are 1e-06: K8/full, 1e-05: K10/full, 0.0001: K10/full. The selected K differs across the primary regularizations. Under the middle regularization, the choices across training samples are sample 0: K10/full, sample 1: K10/full, sample 2: K10/full. These are results of the expanded five-start design; the earlier K5/K6 summaries used K2-K6 and three initializations.

For the primary grid winners, training ARI against the archived annual K3 ranges from 0.0461 to 0.0770. Pairwise agreement between the three primary regularization-selected solutions on the common holdout ranges from 0.1834 to 0.3603; the individual comparisons are reported below.

Lower scikit-learn BIC is preferred within each row's own K1-K10/covariance grid. Each model trains on 100,000 addresses; ARIs use exactly the same training or common 20,000 held-out addresses as the corresponding archived K3 labels. These archived labels are a descriptive comparator, not known truth; the annual model saw these addresses. The fifteen-feature sample-fitted K3 comparison is retained separately in the CSV.

A key additional diagnostic is that 95.94% of cohort rows lie on the affine plane `in_active_day_ratio + out_active_day_ratio - both_active_day_ratio = 1` within tolerance 1e-12. The pooled fifteen-feature matrix is full rank, but the on-plane subsets have lower centered rank. This provides a concrete support-geometry issue to examine when interpreting regularization-floor components; full pooled rank alone is insufficient.

## Full K-by-covariance BIC tables

### Sample 0, regularization 1e-06

| K | spherical | diag | tied | full |
| --- | --- | --- | --- | --- |
| 1 | 4,018,695.0 | 3,833,408.8 | 812,552.3 | 812,552.3 |
| 2 | 3,358,077.6 | 3,222,969.6 | 691,126.9 | -847,380.7 |
| 3 | 3,118,803.0 | 2,942,919.9 | 663,652.1 | -1,488,093.8 |
| 4 | 2,965,053.0 | 2,778,677.6 | 619,470.5 | -2,062,277.4 |
| 5 | 2,812,204.7 | 2,629,988.2 | 558,399.1 | -2,360,037.4 |
| 6 | 2,712,223.8 | 2,486,679.1 | 421,730.0 | -1,994,289.6 |
| 7 | 2,642,181.2 | 2,408,392.7 | 402,654.5 | -2,603,340.7 |
| 8 | 2,554,947.5 | 2,314,829.4 | 356,258.8 | -2,695,049.0 |
| 9 | 2,497,289.4 | 2,249,912.6 | 340,452.7 | -2,584,156.0 |
| 10 | 2,437,940.5 | 2,154,899.3 | 265,834.5 | -2,687,780.3 |

### Sample 0, regularization 1e-05

| K | spherical | diag | tied | full |
| --- | --- | --- | --- | --- |
| 1 | 4,018,695.0 | 3,833,408.8 | 812,559.4 | 812,559.4 |
| 2 | 3,358,077.9 | 3,222,970.1 | 691,134.3 | -669,130.8 |
| 3 | 3,118,803.3 | 2,942,920.3 | 663,666.9 | -1,292,440.2 |
| 4 | 2,965,053.9 | 2,778,677.9 | 619,486.6 | -1,674,358.7 |
| 5 | 2,812,205.6 | 2,629,989.4 | 558,413.5 | -1,800,053.2 |
| 6 | 2,712,225.3 | 2,486,674.9 | 421,745.3 | -1,773,282.1 |
| 7 | 2,642,183.0 | 2,408,394.7 | 402,665.7 | -2,018,119.3 |
| 8 | 2,554,949.5 | 2,314,830.1 | 356,274.4 | -2,188,349.7 |
| 9 | 2,497,287.9 | 2,249,917.1 | 340,455.7 | -2,241,783.5 |
| 10 | 2,437,941.6 | 2,152,532.4 | 265,844.9 | -2,395,742.2 |

### Sample 0, regularization 0.0001

| K | spherical | diag | tied | full |
| --- | --- | --- | --- | --- |
| 1 | 4,018,695.0 | 3,833,408.8 | 813,193.9 | 813,193.9 |
| 2 | 3,358,080.9 | 3,222,974.8 | 691,773.3 | -473,261.4 |
| 3 | 3,118,806.9 | 2,942,925.1 | 664,400.8 | -1,042,121.9 |
| 4 | 2,965,062.3 | 2,778,681.8 | 620,246.4 | -1,209,307.8 |
| 5 | 2,812,215.3 | 2,630,001.8 | 559,172.3 | -1,479,000.4 |
| 6 | 2,712,239.7 | 2,486,666.6 | 422,577.2 | -1,498,067.9 |
| 7 | 2,642,201.7 | 2,408,415.7 | 403,468.6 | -1,679,742.6 |
| 8 | 2,554,970.0 | 2,314,839.4 | 357,102.9 | -1,825,768.4 |
| 9 | 2,497,273.6 | 2,249,965.1 | 341,301.4 | -1,898,918.6 |
| 10 | 2,437,953.4 | 2,171,118.5 | 266,957.9 | -1,981,459.3 |

### Sample 1, regularization 1e-05

| K | spherical | diag | tied | full |
| --- | --- | --- | --- | --- |
| 1 | 4,014,471.7 | 3,833,229.5 | 806,856.0 | 806,856.0 |
| 2 | 3,355,439.9 | 3,221,831.6 | 688,069.1 | -677,605.5 |
| 3 | 3,120,565.1 | 2,940,662.3 | 659,345.8 | -1,302,570.6 |
| 4 | 2,966,518.5 | 2,773,694.8 | 615,793.6 | -1,682,164.2 |
| 5 | 2,812,627.6 | 2,593,368.8 | 553,985.8 | -1,810,188.2 |
| 6 | 2,711,998.9 | 2,482,236.3 | 451,030.0 | -1,933,367.0 |
| 7 | 2,626,738.2 | 2,409,167.4 | 404,140.9 | -2,007,459.3 |
| 8 | 2,554,485.4 | 2,325,200.6 | 360,487.1 | -2,216,673.7 |
| 9 | 2,499,700.4 | 2,220,757.0 | 327,893.2 | -2,308,560.2 |
| 10 | 2,439,088.1 | 2,182,211.6 | 269,518.8 | -2,376,761.8 |

### Sample 2, regularization 1e-05

| K | spherical | diag | tied | full |
| --- | --- | --- | --- | --- |
| 1 | 4,022,901.2 | 3,833,113.8 | 817,304.5 | 817,304.5 |
| 2 | 3,355,952.7 | 3,219,504.6 | 695,679.7 | -676,130.2 |
| 3 | 3,116,974.0 | 2,939,171.0 | 667,305.2 | -1,298,850.1 |
| 4 | 2,961,601.7 | 2,780,794.5 | 623,925.7 | -1,520,133.4 |
| 5 | 2,806,202.9 | 2,634,261.0 | 474,142.3 | -1,821,927.3 |
| 6 | 2,706,623.6 | 2,482,368.8 | 556,344.3 | -1,752,044.4 |
| 7 | 2,621,549.3 | 2,401,059.8 | 517,636.5 | -1,913,666.7 |
| 8 | 2,550,105.2 | 2,317,008.3 | 365,928.6 | -2,189,630.4 |
| 9 | 2,489,583.5 | 2,243,725.0 | 335,534.7 | -2,254,136.5 |
| 10 | 2,432,134.9 | 2,168,984.4 | 277,233.2 | -2,402,812.4 |

## Interpretation and numerical diagnostics

The run contains 200 grid fits and 6 conditional initialization fits. 206 fits succeeded and 206 report convergence. All failed rows and warning messages remain in the fit table.

4 of the five stratum winners are at K10, the upper tested boundary. These are finite-grid selections; a boundary minimum does not identify a resolved optimal K.

Across the five selected solutions, 31 of 48 components have a minimum eigenvalue within 5% of the covariance regularization floor. Part of their fitted thickness is therefore supplied by regularization. There are 0 hard-empty training components; the smallest soft effective count is 1583.1, and the largest covariance condition number is 6.98e+06. The issue can persist in nonempty components: convergence and component size alone do not establish an adequate continuous-density model.

BIC is evaluated at regularized EM estimates, not an unrestricted maximum-likelihood solution. Its usual large-sample model-selection interpretation requires assumptions that are problematic for singular mixtures and partly discrete or lower-dimensional feature support. A strongly negative BIC and a held-out density gain can both reflect concentration around that support; neither establishes behavioural cluster validity.

The global sampled matrix has rank 15 after removing the exact redundant coordinate. Individual subsets of addresses can still lie on lower-dimensional or partly discrete supports. The hard-assignment support table lists constant transformed coordinates, centered ranks and one-direction/single-active-day proportions; these are descriptive hard-cluster diagnostics, not posterior-weighted rank estimates.

### Additional affine-support diagnostic

Exploratory inspection found that 2,407,248 of 2,508,997 cohort rows (95.94%) satisfy `in_active_day_ratio + out_active_day_ratio - both_active_day_ratio = 1` within absolute tolerance 1e-12. This is not a global identity: the exceptions are retained and not assumed to be data errors.

| Training sample | Rows on affine plane / 100,000 | Centered rank of all 15 coordinates | Centered rank within plane |
| --- | --- | --- | --- |
| 0 | 95967 | 15 | 14 |
| 1 | 95998 | 15 | 14 |
| 2 | 95962 | 15 | 14 |

A full-rank pooled matrix can therefore contain a large lower-dimensional subset. Mixture components concentrating on that subset can need regularization even after the globally redundant coordinate is removed. The component-support table records the plane fraction for each selected hard-assigned component. This is an exploratory geometric explanation to check alongside posterior-weighted covariance diagnostics, not a proof that every floor flag has the same cause. Feature construction and any further reparameterization require a separately documented follow-up.

### Agreement between primary regularization-selected solutions

| Regularization pair | Selected K pair | ARI on common holdout |
| --- | --- | --- |
| 1e-06/1e-05 | 8/10 | 0.3483 |
| 1e-06/0.0001 | 8/10 | 0.1834 |
| 1e-05/0.0001 | 10/10 | 0.3603 |

These compare the full selected solutions, including any change in K. They do not isolate regularization at fixed K. Matching component counts would not by itself establish matching assignments.

## Fixed-K3 estimator comparison

| Covariance at reg=1e-5 | BIC | ARI vs archived annual K3, training | ARI vs same-sample 15-feature K3, training |
| --- | --- | --- | --- |
| spherical | 3,118,803.3 | 0.6311 | 0.6702 |
| diag | 2,942,920.3 | 0.5297 | 0.5274 |
| tied | 663,666.9 | 0.4376 | 0.3683 |
| full | -1,292,440.2 | 0.0958 | 0.0846 |

The selected model can have a different K, which itself affects agreement with K3. This fixed-K table helps distinguish that effect from the estimator comparison. The same-sample comparator shares the fifteen-feature representation, training addresses and scaler; the archived annual comparator additionally differs in representation and training scope. The fixed-K fits do not replace the unrestricted finite-grid selection.

## Additional initialization checks

| Regularization | Seed | K | Covariance | BIC | Converged | ARI vs archived K3, training |
| --- | --- | --- | --- | --- | --- | --- |
| 1e-06 | 492 | 8 | full | -2,695,049.0 | True | 0.0461 |
| 1e-06 | 493 | 8 | full | -2,463,494.8 | True | 0.0841 |
| 1e-06 | 494 | 8 | full | -2,678,783.4 | True | 0.0860 |
| 1e-05 | 492 | 10 | full | -2,395,742.2 | True | 0.0731 |
| 1e-05 | 493 | 10 | full | -2,390,887.3 | True | 0.0633 |
| 1e-05 | 494 | 10 | full | -2,401,970.5 | True | 0.0733 |
| 0.0001 | 492 | 10 | full | -1,981,459.3 | True | 0.0770 |
| 0.0001 | 493 | 10 | full | -1,985,675.7 | True | 0.0701 |
| 0.0001 | 494 | 10 | full | -1,982,813.6 | True | 0.0721 |

| Regularization | Seed pair | ARI on common holdout |
| --- | --- | --- |
| 1e-06 | 492/493 | 0.2946 |
| 1e-06 | 492/494 | 0.5262 |
| 1e-06 | 493/494 | 0.3936 |
| 1e-05 | 492/493 | 0.6117 |
| 1e-05 | 492/494 | 0.9718 |
| 1e-05 | 493/494 | 0.6067 |
| 0.0001 | 492/493 | 0.7857 |
| 0.0001 | 492/494 | 0.7855 |
| 0.0001 | 493/494 | 0.8161 |

At regularization 1e-6, the same selected K/covariance structure gives common-holdout ARIs of 0.2946-0.5262 across the three optimizer seeds. Thus the five-start optimizer search does not produce invariant assignments even with training data, scaler and model structure fixed. This is optimizer sensitivity, distinct from the sampling and regularization comparisons.

These repeats refit only the primary grid winner's K/covariance at each regularization. They assess conditional optimizer sensitivity and do not show that the entire grid ranking is invariant across optimizer seeds.

## Further samples and held-out density

| Training samples | Selected K pair | Winner ARI on common holdout |
| --- | --- | --- |
| 0/1 | 10/10 | 0.7982 |
| 0/2 | 10/10 | 0.6329 |
| 1/2 | 10/10 | 0.6059 |

The training samples overlap, and all evaluation addresses come from the same cohort. Different sample-specific scalers are part of these comparisons. Only the middle regularization was repeated across training samples, so sample-by-regularization interactions remain untested.

Held-out log density is evaluated without fitting the scaler or model on those addresses. It checks density generalization under this representation; it is not a behavioural validation score. The BIC winners were selected using training BIC, not the holdout. Because the holdout was inspected for the full grid, it is not an untouched future final test set. Rankings across different fitted scalings or regularizations are not merged.

## Verification and paper implications

The separate computational audit passed for 206 successful mixtures and three train-only scalers. Direct Cholesky mixture log densities, explicit BIC parameter counts, integer-pair ARIs, covariance eigenvalues, reconstructed indices and winner selection were checked. Maximum direct log-density error was 4e-08; maximum recalculated BIC error was 1.91e-05. 18 focused ADAC tests passed, including 6 Week 2 tests.

The roadmap's required GMM comparison is now available beyond diagonal covariance: full K-by-covariance tables, finite-grid selected models and matched-address K3 agreement. Scientific interpretation remains conditional on Gaussian density assumptions, regularization, candidate range and optimization. A different BIC-selected component count is not proof of a different number of behavioural groups. The original manuscript remains unchanged, and independent external statistical review remains outstanding.

## Figures

Each curve uses the recorded finite BIC values. A red cross marks a fit that did not report convergence, if present; those fits remain visible but are excluded from the declared converged-candidate selection.

![Primary BIC sensitivity](../../results/adac/week2_gmm_20261213/primary_bic_sensitivity.png)

![Full covariance BIC curves](../../results/adac/week2_gmm_20261213/full_covariance_bic.png)
