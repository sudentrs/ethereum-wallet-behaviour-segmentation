# Week 0 preparation package

Completed preparation checks: 11 December 2026. Repository baseline: `7d1bb12`. This package is separate from the original manuscript and preliminary notes. All prose is in English; no new analysis results are claimed and nothing has been submitted, released or sent to the supervisor.

| Roadmap item | Outcome | Evidence |
|---|---|---|
| Author instructions | Checked against the official journal page | [Journal checks](JOURNAL_REQUIREMENTS.md) |
| Page expectations | No numeric ceiling found; ten examples measured separately | [Length calibration](FULL_TEXT_REVIEW.md#length-and-presentation-calibration) |
| JCR quartile | Verified in the live Clarivate profile: 2025, Statistics & Probability, Q1, 35/170 | [Journal checks](JOURNAL_REQUIREMENTS.md#jcr-verified-directly) and `jcr_verification.json` |
| 8--10 recent ADAC papers | Ten focused full-text readings, issue years 2022--2026 | [Reading matrix and notes](FULL_TEXT_REVIEW.md) |
| Core validation literature | Eight specified sources verified and included | [Core source map](CORE_LITERATURE_MAP.md) and [reference audit](REFERENCE_AUDIT.md) |
| Bibliographic verification | Current 16, core eight and legacy nine entries accounted for; corrected pool of 38 | [Audit](REFERENCE_AUDIT.md), `reference_audit.csv`, [BibTeX](adac_verified_references.bib) |
| Springer template groundwork | Official class/style and separate manuscript/title-page starters | [Template directory](../../overleaf/adac_week0/README.md) |
| Weekly update | English draft prepared, not sent | [Supervisor draft](WEEKLY_UPDATE_DRAFT.md) |

## What completion means

The preparation deliverables are assembled. The ten readings are focused full-text methodological assessments, not independent checks of the papers' proofs, code or every cited work. Metadata verification covers identity and bibliographic fields; final citation-to-claim review belongs to manuscript authoring. The template is a starter with visible drafting placeholders, not a completed ADAC article. None of these checks freezes the exploratory refit, GMM or stability results.

The later analysis tasks remain unchanged: diagnose mixture components and regularization, compare additional samples and held-out splits, formalize the network null, and obtain independent statistical review. Later writing includes the stability ladder, revised article structure, results integration and anonymity review.

## Provenance and reproducibility

`reference_metadata.json` records normalized bibliographic facts and source URLs. `source_manifest.json` records retrieval evidence and hashes for the review corpus and original local sources. `template_provenance.json` records the official package version and hashes. `verification.json` records the package checks and compilation results.

Full publisher bodies and downloaded research PDFs are held only in the ignored `tmp/adac_week0_sources/` cache for local review. They are not reproduced or redistributed in this package. The original `docs/ADAC_LITERATURE_WORKING.md`, `docs/adac_core_references.bib`, manuscript sources, PDFs and analysis tables are retained as the earlier snapshot.
