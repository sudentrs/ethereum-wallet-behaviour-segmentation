# ADAC full-text review for Week 0

Reviewed 11 December 2026. This is a focused methodological reading of ten ADAC articles, not a systematic review or a replication of their results. Selection covers validation, benchmark design, initialization, representation, mixture specification and large-data computation. The window is issue years 2022--2026; online publication years are recorded separately in the metadata. No claim is made that all ten are specifically stability papers.

For every selected article, the publisher's complete HTML body was available through the public retrieval used in this session. Introduction, methods/design, evaluation/results and conclusions were examined. Mathematical proofs and supplementary code were not independently verified. Local source hashes are recorded in `source_manifest.json`; copyrighted article bodies remain in the ignored `tmp/adac_week0_sources/` cache rather than this documentation package.

## Reading matrix

| Work and verified citation key | Sections examined | Role in our paper | Important boundary |
|---|---|---|---|
| [Ullmann et al. (2023)](https://doi.org/10.1007/s11634-022-00496-5), `ullmann2023optimism` | 3--7 | Evaluation design and selective reporting | An illustrative algorithm study, not our empirical validation |
| [Chacon and Rastrojo (2023)](https://doi.org/10.1007/s11634-022-00491-w), `chacon2023minimum` | 1--4; theorem statement in 2 | ARI interpretation | Fixes the numbers of clusters, not the observed marginal cluster sizes |
| [Costa et al. (2023)](https://doi.org/10.1007/s11634-022-00521-7), `costa2023benchmarking` | 3--6 | Factorial comparisons and distribution plots | Mixed-type simulations with known generating groups |
| [Hennig (2022)](https://doi.org/10.1007/s11634-021-00478-z), `hennig2022comparison` | 2--4 | Closest precedent for disagreement between validity criteria | K is supplied; does not establish our K |
| [Lampainen et al. (2026)](https://doi.org/10.1007/s11634-025-00661-6), `lampainen2026incremental` | 2--6 and 7 | Optimization quality versus validity and computational cost | A new optimization algorithm, unlike our protocol |
| [Grane and Scielzo-Ortiz (2026)](https://doi.org/10.1007/s11634-026-00701-9), `grane2026robust` | 2--5, especially 3.2 | Separate data-generation and sampling variability | Closely related design principle already exists |
| [Szepannek et al. (2025)](https://doi.org/10.1007/s11634-024-00595-5), `ordinal2025mixed` | 2--5 | Representation/distance and benchmark failures | Ordinal and categorical features differ from our count representation |
| [Malsiner-Walli et al. (2026)](https://doi.org/10.1007/s11634-025-00640-x), `withoutpain2025` | 2--5 | Components, clusters and specification sensitivity | Categorical Bayesian mixtures, not a Gaussian BIC comparator |
| [Aschenbruck et al. (2026)](https://doi.org/10.1007/s11634-025-00639-4), `aschenbruck2026initialization` | 2--6 | Initialization as a separate experimental factor | k-prototypes simulations, not our k-means results |
| [Bouguelia (2026)](https://doi.org/10.1007/s11634-026-00671-y), `differentiable2026activity` | 3--5 | Behavioural application and reporting model sensitivity | Labelled activity benchmarks differ from unlabeled wallets |

Citation keys preserve stable identifiers, even where a key contains an online year and the verified reference uses the later issue year.

## Notes from the full texts

### Ullmann et al.

Sections 3--4 vary dataset selection, tuning and comparator selection; Sections 5--6 discuss preprocessing and independent validation. The reported example shows how selective evaluation can favor an algorithm. For our design, retain unfavorable GMM and stability results, document all candidate settings, and distinguish development data from later validation. Its independence argument does not turn repeated splits of one wallet sample into independent datasets.

### Chacon and Rastrojo

Section 2 defines clustering size as its number of groups, r or s. Theorem 1 minimizes ARI over an arbitrary number of observations for those group counts; fixing n or the observed marginals is a different restriction. Section 3 supplies examples and Section 4 explains interpretation. Correct the earlier matrix's ambiguous reference to cluster sizes. A low ARI describes partition disagreement; this result supplies no validity threshold for the Ethereum groups.

### Costa et al.

Section 4 varies simulation factors including overlap, sample size, group counts, variable composition, imbalance and sphericity. Section 5 reports ARI/AMI distributions and interactions, rather than a universal winner. Use this as a model for presenting perturbations and distributions. Their external recovery scores use generating labels; our comparisons with a fitted reference do not have that interpretation.

### Hennig

Section 2 compares nine methods on 42 real datasets, with supplied K; 30 datasets have reference classifications. Sections 2.3--2.5 separate internal characteristics, calibrated criteria and external agreement. Sections 3--4 show that these views need not align. This is a direct precedent for the general disagreement argument. Our contribution must specify the operational protocol and the evidence supplied by the wallet example; disagreement alone is insufficient as a novelty claim.

### Lampainen et al.

Section 6 compares the incremental method with five alternatives using objective error, runtime and selected validity measures; additional labelled and simulated data support external checks. Stochastic competitors receive repeated runs. The validity-index comparison is not identical for every competitor, which limits blanket rankings. Separate optimization accuracy, computational budget and scientific interpretation in our own comparisons. This article proposes an algorithm; our revision should not imply equivalent algorithmic novelty.

### Grane and Scielzo-Ortiz

Section 3.2 explicitly separates varying the data-generation seed from varying the sampling seed, using repeated runs. Sections 3--4 examine imbalance, outliers, representation and computational trade-offs. The conclusions also identify settings where conventional methods outperform the proposals. This is an especially relevant precedent: cite it when motivating separate perturbation sources, and explain the additional questions our protocol addresses. Their simulation stability does not validate our observed wallet partition.

### Szepannek et al.

Sections 2--3 define a distance modification and implementation; Section 4 benchmarks recovery and runtime. The authors disclose failed comparator fits and compare both a common successful subset and the wider simulation set. This supports recording failures and denominators alongside scores. Section 5 separates local convergence from the need for multiple initializations. The paper addresses mixed data, so it motivates comparison design rather than prescribing a distance for our numerical features.

### Malsiner-Walli et al.

Sections 2--3 distinguish upper-level clusters from lower-level latent classes and specify identifiability through shrinkage. Section 4 varies prior settings and uses simulations plus a substantive application. Section 5 emphasizes the role of these choices. Use it to explain why fitted components and substantive groups need not coincide. It offers neither a diagnosis of our Gaussian covariance singularity nor evidence that K5 or K6 is correct.

### Aschenbruck et al.

Sections 2--3 distinguish repeated random starts from specific prototype-selection strategies. Section 4 compares initialization strategies under factorial scenarios using objective values, ARI, silhouette and time; Sections 5--6 discuss application and limitations. Use separate random-number streams and computational budgets for initialization and sampling. Agreement across starts answers an optimization question; it cannot substitute for resampling or representation checks. The reported benchmark is for mixed-type k-prototypes.

### Bouguelia

Sections 3--4 describe the differentiable model, comparator tuning, repeated runs and internal/external evaluation measures; Section 4.6 examines hyperparameter sensitivity. Section 5 discusses subjectivity and possible domain feedback. Its labelled activity tasks permit external accuracy measures unavailable for our wallet segments. It is useful for behavioural framing and reporting practice, with lower priority than the direct validation precedents. Do not import its semantic performance claims into our unlabeled setting.

## Length and presentation calibration

| Article | Published page span or checked PDF length | Pages |
|---|---|---:|
| Ullmann et al. | 17:211--238 | 28 |
| Chacon and Rastrojo | 17:125--133 | 9 |
| Costa et al. | 17:701--724 | 24 |
| Hennig | 16:201--229 | 29 |
| Lampainen et al. | Online-first PDF; includes appendices and references | 62 |
| Grane and Scielzo-Ortiz | 20:923--963 | 41 |
| Szepannek et al. | 19:749--767 | 19 |
| Malsiner-Walli et al. | 20:1033--1068 | 36 |
| Aschenbruck et al. | 20:1159--1188 | 30 |
| Bouguelia | Online-first PDF; includes references | 33 |

The selected sample spans 9--62 pages, median 29.5. These are total published lengths, not submitted manuscript limits or a representative journal-wide survey. Technical proofs, extended experiments and appendices explain some long examples. The official author instructions inspected on 11 December contain no numerical manuscript page ceiling. Use 25--30 single-column main-text pages including references as an internal drafting budget only, then reassess after moving detailed daily/participation analyses to the supplement.

Useful presentation choices: declare the evaluation question before each comparison; separate the methods/design from results; show distributions and failed fits; report runtime/optimization settings; put extensive factor grids and diagnostics in the supplement. The final layout should make ARI, cluster-wise Jaccard and prediction strength visibly distinct.

## Additional records screened, not counted as full-text reviews

- [Comparison of internal evaluation criteria in hierarchical clustering of categorical data](https://doi.org/10.1007/s11634-024-00592-8): publisher abstract and metadata inspected; no full-text assessment recorded here.
- [Clustering genomic words in human DNA using peaks and trends of distributions](https://doi.org/10.1007/s11634-019-00362-x): contextual older article from the initial matrix, not part of the ten recent methodological readings.

## Consequences for the revision

The defensible framing is an explicit, reusable reporting protocol and an auditable large-scale application. The literature already separates validation criteria and perturbation mechanisms. Avoid claiming to introduce clustering stability, layered reasoning in general, or the first observation that validity criteria disagree. The proposed protocol still needs a precise input/output specification and later methodological checks; completing this literature preparation does not settle those analyses.
