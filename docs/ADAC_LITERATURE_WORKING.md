# ADAC literature: working evidence matrix

This is a starting matrix, not a completed review of 8--10 recent ADAC articles. Check full texts before using detailed claims in the manuscript.

The [journal submission instructions](https://link.springer.com/journal/11634/submission-guidelines) specify double-anonymous review, an anonymized manuscript and supplementary files, and a separate title page. They also specify author-year citations, 150--250 abstract words, 4--6 keywords, MSC codes and disclosure of LLM use beyond qualifying copy editing. The public repository and preprint timing require an anonymity review. JCR quartile and a specific page limit remain unverified.

| Work | Relevance | Scope/limitation |
|---|---|---|
| [von Luxburg (2010)](https://doi.org/10.1561/2200000008) | Overview of clustering stability and selecting K by stability. | Stability depends on its definition and does not establish semantic validity. |
| [Ben-Hur et al. (2002)](https://psb.stanford.edu/psb-online/proceedings/psb02/benhur.pdf) | Subsampling and perturbation-based pairwise stability. | Motivation for distributional rather than single-score reporting. |
| [Lange et al. (2004)](https://doi.org/10.1162/089976604773717621) | Stability-based validation of clustering solutions. | Compare assumptions and predictive assignment rules before claiming novelty. |
| [Tibshirani and Walther (2005)](https://doi.org/10.1198/106186005X59243) | Prediction strength for choosing cluster counts through reproducibility across splits. | Depends on split, assignment rule and the weakest validation cluster. |
| [Hennig (2007)](https://doi.org/10.1016/j.csda.2006.11.025) | Bootstrap Jaccard examines stability separately for each cluster. | Matching and duplicate handling must be specified; stability is not sufficient for validity. |
| [Hennig (2015)](https://doi.org/10.1016/j.patrec.2015.04.009) | Challenges the idea that every dataset has one unique true clustering. | Supports cautious task-specific interpretation. |
| [Steinley (2004)](https://doi.org/10.1037/1082-989X.9.3.386) | Examines properties and limitations of adjusted Rand index. | Supports interpreting ARI alongside other measures. |
| [Meila (2007)](https://doi.org/10.1016/j.jmva.2006.11.013) | Variation of information compares partitions through an information-theoretic distance. | A complementary measure, not yet implemented in the new experiments. |
| [Tavares et al. (2019), ADAC](https://doi.org/10.1007/s11634-019-00362-x) | Applied clustering with indices and cluster stability. | Different domain and small sample; useful presentation comparison, not direct benchmark. |
| [Lampainen et al. (2026), ADAC](https://doi.org/10.1007/s11634-025-00661-6) | Large-data clustering and cluster validity reporting. | Algorithmic contribution differs from our assessment protocol. |
| [Grane and Scielzo-Ortiz (2026), ADAC](https://doi.org/10.1007/s11634-026-00701-9) | Robust large-data clustering, simulations and method comparisons. | Provides a useful benchmark for methodological rigor; a different mixed-data method. |
| [Clustering large mixed-type data with ordinal variables, ADAC](https://doi.org/10.1007/s11634-024-00595-5) | Compares clustering methods under mixed-data scenarios. | Not a stability paper; useful for comparison design rather than a direct precedent. |
| [Without pain: clustering categorical data using a Bayesian mixture, ADAC](https://doi.org/10.1007/s11634-025-00640-x) | Model-based clustering and uncertainty about component counts. | Categorical Bayesian model; not a Gaussian BIC baseline. |
| [An effective differentiable clustering approach for human activity recognition, ADAC](https://doi.org/10.1007/s11634-026-00671-y) | Recent behavioural application and analysis of hyperparameters. | Task and method differ; assess full text before citing as methodological precedent. |
| [Minimum adjusted Rand index for two clusterings of a given size, ADAC](https://doi.org/10.1007/s11634-022-00491-w) | ARI limits depend on cluster sizes. | Useful for interpreting ARI, not an external validity test. |
| [Ullmann et al., over-optimistic evaluation and reporting of novel cluster algorithms, ADAC](https://doi.org/10.1007/s11634-022-00496-5) | Shows how selective data, parameter and comparator choices distort evaluation. | Directly motivates predeclared and unfavorable-comparison reporting. |
| [Benchmarking distance-based partitioning methods for mixed-type data, ADAC](https://doi.org/10.1007/s11634-022-00521-7) | Compares recovery under varied simulated data properties. | Ground-truth simulations differ from our unlabeled real dataset. |

Remaining: identify and assess additional recent ADAC work; verify full bibliographic metadata, methodological distinctions and paper lengths; build a reviewed BibTeX. Do not cite papers solely to reach a numerical reference target.
