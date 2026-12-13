# Week 2: Gaussian mixtures and BIC

This package addresses the second mandatory analysis in the ADAC revision plan. The experiment is separate from the original manuscript and earlier GMM runs. The design was recorded on 13 December 2026 after the earlier exploratory findings and before the new fits.

Completed: 200 grid fits, six conditional initialization fits, a passed separate computational audit of all 206 models, and 18 passing focused tests. All retained fits report convergence. These checks establish computational consistency, not a uniquely correct behavioural K or independent external statistical review.

## Deliverables

- [Protocol and interpretation boundaries](PROTOCOL.md)
- [Results, full BIC matrices and interpretation](RESULTS.md)
- [Neutral-voice English research update](WEEKLY_UPDATE_DRAFT.md), not sent
- Producer: `scripts/adac_week2_gmm.py`
- Separate numerical verifier: `scripts/audit_adac_week2.py`
- Tables and figures: `scripts/summarize_adac_week2.py`
- Focused analytical tests: `tests/test_adac_week2.py`
- [Compact outputs and audit records](../../results/adac/week2_gmm_20261213/README.md)

## Reproduction

Use the recorded scikit-learn 1.8.0 environment, verified local raw features, published cohort, archived annual labels/manifest, and the verified Week 1 transformed-matrix cache. These local data and large caches are not redistributed. All dependency paths and hashes are recorded in the input audit. If the Week 1 matrix cache is missing, reproduce Week 1 preparation first; do not substitute an unverified matrix.

```text
python scripts/adac_week2_gmm.py --out PATH_TO_FRESH_OUTPUT
python scripts/audit_adac_week2.py --directory PATH_TO_COMPLETED_OUTPUT
python scripts/summarize_adac_week2.py --directory PATH_TO_COMPLETED_OUTPUT
python -m unittest discover -s tests -p "test_adac*.py" -v
```

Use `--prepare-only` to validate and prepare inputs. An unchanged producer, protocol, environment and output directory can be continued using `--resume`. Per-model caches allow restart without refitting completed candidates. Settings/source mismatches stop a resumed run.

For the 13 December execution, distinct grid blocks were precomputed concurrently: secondary samples and blocks of later primary regularizations. Conditional initialization checks were started only after their entire primary selection grid was complete. Each fit still used three numerical threads and the same declared estimator settings; concurrent tasks wrote different model IDs, and the primary producer collected/exported all records. Concurrency does not change the statistical grid or create independent validation datasets. Per-fit elapsed times include concurrent load and are not standalone hardware benchmarks.

## Scope of completion

Completion requires the full 200-fit grid, conditional initialization checks, `completion.json`, a passed `computational_audit.json`, generated result tables and `package_verification.json`. A fitting-complete marker alone does not establish a scientifically final model selection. Four covariance families are covered; the full fourteen-model mclust collection is not claimed. Boundary, covariance-floor, initialization and same-cohort limitations remain explicit.

The original paper, Week 0/1 records, earlier GMM outputs and existing weekly PDF remain separate. No submission, release, supervisor message or new Git push is performed by this package.
