# Separate Springer Nature starter

Prepared 11 December 2026 for Week 0. Original `overleaf/main.tex`, `overleaf/supplementary.tex` and `paper/` are unchanged. This directory is a drafting scaffold, not the rewritten paper.

- `main.tex`: anonymous review starter using `sn-basic` author--year citations and the planned seven-section structure. Its abstract and body contain explicit drafting placeholders.
- `title_page.tex`: separate identifying-page starter; authors must supply and confirm every factual declaration.
- `references_check.tex`: internal fixture printing the complete verified pool. It is not a submission manuscript and does not imply that all pool entries should be cited.
- `sn-jnl.cls` and `sn-basic.bst`: official version 3.1 (December 2024), copied without modification. The source and hashes are in `docs/adac_week0/template_provenance.json`.

Run from this directory with a TeX distribution supporting the official class:

```text
tectonic main.tex
tectonic title_page.tex
tectonic references_check.tex
```

The bibliography path points to `docs/adac_week0/adac_verified_references.bib`. Before moving this directory to an external editor, place a copy of that BibTeX alongside the manuscript, update the path, and include the class/style and required figures. Before submission, replace all drafting placeholders, review references in context, complete author statements and inspect anonymity.

Local compilation evidence is recorded in `docs/adac_week0/verification.json`. Build products and page renderings used for inspection are kept under the ignored `tmp/adac_week0_compile/` directory.

The starter retains the official sample's `pdflatex` class option. In this class that option suppresses its legacy `breakurl` branch, which otherwise fails during a Tectonic/XeTeX shipout. The vendor class is unchanged.
