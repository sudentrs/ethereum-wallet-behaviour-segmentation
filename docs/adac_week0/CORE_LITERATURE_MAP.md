# Core validation references and writing placement

Bibliographic identity checked 11 December 2026. These eight sources are included in `adac_verified_references.bib`. The table maps the roadmap's requested reading to a writing purpose; it is not a claim that all eight full texts, proofs or implementations were independently audited in this Week 0 session. The ten full-text ADAC assessments are recorded separately.

| Source | Verified locator | Intended use in the revision | Interpretation to retain |
|---|---|---|---|
| von Luxburg (2010) | [2(3):235--274](https://doi.org/10.1561/2200000008) | Stability background | Specify the perturbation and the target of reproducibility |
| Ben-Hur, Elisseeff and Guyon (2002) | [PSB, 6--17](https://doi.org/10.1142/9789812799623_0002) | Subsampling motivation | Pairwise similarities describe a perturbation distribution |
| Lange et al. (2004) | [16(6):1299--1323](https://doi.org/10.1162/089976604773717621) | Stability-based validation design | Compare prediction/assignment rules before claiming equivalence |
| Tibshirani and Walther (2005) | [14(3):511--528](https://doi.org/10.1198/106186005X59243) | Prediction strength | Define the split, within-group pair measure and aggregation |
| Hennig (2007) | [52(1):258--271](https://doi.org/10.1016/j.csda.2006.11.025) | Cluster-wise bootstrap assessment | State matching and duplicate handling; show each cluster |
| Hennig (2015) | [64:53--62](https://doi.org/10.1016/j.patrec.2015.04.009) | Cluster meaning and task dependence | A reproducible partition need not be a unique substantive taxonomy |
| Steinley (2004) | [9(3):386--396](https://doi.org/10.1037/1082-989X.9.3.386) | ARI properties | Keep partition agreement distinct from substantive validity |
| Meila (2007) | [98(5):873--895](https://doi.org/10.1016/j.jmva.2006.11.013) | Complementary partition distances | Variation of information is not yet a new result of our experiments |

Additional methods entries cover [BIC](https://doi.org/10.1214/aos/1176344136), [mclust's covariance structures](https://doi.org/10.32614/RJ-2016-021) and [calibrated validity aggregation](https://doi.org/10.1007/s11222-020-09958-2). Their presence does not mean the optional aggregated-index experiment has been implemented. In particular, the four covariance families in the current scikit-learn comparison do not constitute the entire mclust covariance-model collection.

Before the analytical audit, check the exact estimator, resampling universe, matching and aggregation definitions against the original methods. Treat numerical cutoffs as context-dependent references, not universal validity guarantees.
