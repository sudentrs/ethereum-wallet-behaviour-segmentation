# Week 1: leakage-free subset refits

Run date: 12 December 2026. This package addresses the first mandatory analysis in the ADAC roadmap: keep the original 50k evaluation addresses out of both reference and subset training, learn preprocessing on the associated training set, and record ARI distributions and provenance.

## Deliverables

- [Protocol and reproduction command](PROTOCOL.md)
- [Results, interpretation and old/new comparison](RESULTS.md)
- [Supervisor update draft](WEEKLY_UPDATE_DRAFT.md)
- [Compact result directory](../../results/adac/week1_leakage_free_20261212/README.md)
- Producer: `scripts/adac_week1_refit.py`
- Separate computational verifier: `scripts/audit_adac_week1.py`
- Descriptive table/figure producer: `scripts/summarize_adac_week1.py`
- Leakage, row-order and pair-count checks: `tests/test_adac_week1.py`

## Scope of completion

The completion and computational audit records must be present and successful before treating the package as finished. The analysis covers the original holdout, matching 100k and 80% training-address samples, and two additional randomly drawn 50k holdouts. Its full grid has 450 subset fits, 15 reference fits and 93 distinct train-fitted scalers.

The computational check is performed separately from fitting and recomputes sample membership, scaler parameters, ARIs and summaries. It is not an external human statistical review. All experiments reuse the same cohort; reference, preprocessing and row-order changes limit interpretation of comparisons. These are research results for author review, not frozen manuscript claims.

The original manuscript, earlier analysis files and Week 0 preparation are retained. New scientific outputs reside in their own directory. Large matrices, index arrays and per-fit predictions remain local under `local_cache/`; the compact CSV/JSON records and figure are available for later repository review. No submission, release or message to the supervisor is made by this task.
