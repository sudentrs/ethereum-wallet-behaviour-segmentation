# ADAC journal preparation checks

Verified 11 December 2026. Primary source: [ADAC Instructions for Authors](https://link.springer.com/journal/11634/submission-guidelines), sections Editorial procedure, Title Page, Classification code, Text, References, Competing Interests and Authorship principles.

## Verified requirements

| Item | Requirement |
|---|---|
| Review | Double-anonymous; anonymize manuscript and associated files |
| Title page | Separate author/contact/affiliation page; acknowledgements, funding and disclosures belong there |
| Abstract | 150--250 words; no undefined abbreviations or unspecified references |
| Keywords | 4--6 |
| Classification | Appropriate MSC codes |
| Source format | LaTeX recommended; editable sources, styles, figures and compiled PDF; Word also accepted |
| Headings | Decimal numbering; at most three levels |
| Citations | Author--year |
| Reference list | Alphabetical; cited, published/accepted works; full DOI links where available |
| Statements | Funding, interests, applicable ethics/consent, availability and contributions; separate title page for review |
| AI use | Document substantive LLM use; qualifying copy editing is exempt; authors remain accountable |
| Page ceiling | No numerical manuscript page limit found in the inspected instructions |

The absence of a stated ceiling does not establish unlimited length. [The ten-article reading sample](FULL_TEXT_REVIEW.md#length-and-presentation-calibration) supplies empirical calibration, not a rule.

## JCR verified directly

The Sabanci Information Center [database directory](https://bm.sabanciuniv.edu/databases-e-resources-1) provides a [JCR access route](https://icproxy.sabanciuniv.edu:2047/login?url=https://jcr.clarivate.com). That route opened the live Clarivate application in this session. The journal was searched by its full name and checked against ISSN 1862-5347 and eISSN 1862-5355.

Source: [Clarivate ADAC profile, JCR year 2025](https://jcr.clarivate.com/jcr-jp/journal-profile?journal=ADV%20DATA%20ANAL%20CLASSI&year=2025). Visible JIF ranking table:

| JCR data year | Category | JIF rank | JIF quartile | JIF percentile |
|---|---|---|---|---:|
| 2025 | Statistics & Probability | 35/170 | Q1 | 79.7 |
| 2024 | Statistics & Probability | 71/169 | Q2 | 58.3 |
| 2023 | Statistics & Probability | 54/168 | Q2 | 68.2 |

The selected 2025 profile shows JIF 2.1 and SCIE indexing. The search page identifies its latest dataset update as 14 October 2026. Keep the data year (2025) separate from the year of the access/release (2026). JCI and SCImago/SJR quartiles are different metrics. No library credentials were requested or stored. The minimal transcription is retained in `jcr_verification.json`.

## Prepared files and later authoring tasks

The independent starter is in `overleaf/adac_week0/`. It uses the official sn-jnl class and the author--year sn-basic style; a separate title-page starter avoids author identifiers in the review manuscript. The official package source, version and hashes are recorded in `template_provenance.json`.

Our next authoring actions, rather than additional journal rules, are:

1. Replace the starter's explicit drafting placeholders only after results are audited; the current starter is not a submission-ready article.
2. Convert the current IEEE numeric citations to the verified bibliography and review every citation in context.
3. Draft the abstract after deciding which results can be frozen. Do not promote the exploratory GMM rankings to definitive K selection.
4. Confirm author statements with the authors; placeholders must never be treated as factual declarations.
5. Inspect PDF metadata, self-citations, repository links, supplements and artifact filenames for identifying information before submission.
6. Check preprint timing against the anonymity requirements before any upload. No preprint or release is created by this Week 0 task.
