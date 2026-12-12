# Reference audit

Checked 11 December 2026 against publisher-deposited Crossref metadata, publisher article pages, DataCite, the PSB proceedings and the JMLR record. The verified bibliography is `adac_verified_references.bib`; `reference_metadata.json` retains normalized facts and evidence URLs. This verifies bibliographic identity, not that every sentence in the manuscript is supported by its citation.

## Scope

All 16 entries embedded in `overleaf/main.tex`, all eight entries in `docs/adac_core_references.bib`, and all nine legacy entries in `overleaf/references.bib` were accounted for. Repeated identities are deduplicated in the new bibliography. The ten full-text ADAC readings and three methods references (BIC, mclust and calibrated validity aggregation) extend the working pool. The final pool contains 38 verified identities, close to the roadmap's approximate target without padding.

Original manuscript, legacy bibliography and preliminary documents are preserved. Use the separate verified file when preparing the ADAC manuscript. The detailed disposition of each original entry is in `reference_audit.csv`.

## Corrections and exclusions

| Record | Finding | Disposition in the new file |
|---|---|---|
| Victor (2020) | Legacy BibTeX DOI differs from the valid DOI in the main paper | Use `10.1007/978-3-030-51280-4_33`; the legacy DOI returned no Crossref record |
| Bonifazi et al. (2022) | Legacy BibTeX adds Cauteruccio and Terracina; publisher record lists four authors | Retain Bonifazi, Corradini, Ursino and Virgili; main paper already has this author list |
| T-EDGE (2020) | Legacy BibTeX has a different author list | Use Dan Lin, Jiajing Wu, Qi Yuan and Zibin Zheng; main paper's initials already agree |
| Agarwal and Barve | Legacy full given names do not match the published paper | Use Rachit Agarwal, Shikhar Barve and Sandeep Kumar Shukla; prefer the published 2021 article to the duplicate preprint entry |
| Functional classification of bitcoin addresses | Legacy entry has no authors | Add Febrero-Bande, Gonzalez-Manteiga, Prallon and Saporito from Crossref; keep as an optional domain reference |
| `shen2023ethident` | Claimed IEEE DOI returns 404; title/authors/year mix incompatible records | Quarantine the original entry; exclude from verified bibliography. A real Shen et al. chapter exists at `10.1007/978-981-16-7993-3_1`, but that does not validate this purported IEEE/Ethident citation |
| Ben-Hur et al. | Crossref records December 2001 for the 2002 proceedings | Use the 2002 PSB proceedings year shown on the article; add verified DOI `10.1142/9789812799623_0002` |
| Hennig (2015) | Core entry omits volume and pages | Add volume 64, pages 53--62 |
| Steinley (2004) | Crossref title contains an apparent `Arable` transcription error | Preserve `Arabie`, corroborated by the MEDLINE record through Europe PMC |
| mclust 5 | Crossref first page is 289 and names contain punctuation defects | Use publisher article's 289--317 and T. Brendan Murphy / Adrian E. Raftery |
| Recent ADAC entries | DOI year, online year and issue year can differ | Use issue year with assigned volume/pages; otherwise online year and DOI, with no invented volume/pages |

The `withoutpain2025` key is retained as an identifier but its reference uses the verified 2026 issue year. A citation key's digits do not determine the bibliographic year.

## Sources without routine Crossref article records

- **ERC-20 Trading 2022:** [DataCite](https://api.datacite.org/dois/10.7910/DVN/5P82QC) verifies Shahar Somin, Harvard Dataverse, 2025. Current metadata lists version 2.1; this is not proof that our analysis used that exact version. Cite the dataset DOI and retain the project's existing input hashes separately.
- **Vinh et al. (2010):** [JMLR's own record](https://jmlr.org/papers/v11/vinh10a.html) verifies authors, title and 11:2837--2854. No DOI is invented.
- **Holm (1979):** [the original JSTOR issue contents](https://www.jstor.org/stable/i412579) and [Wiley's anniversary editorial](https://onlinelibrary.wiley.com/doi/toc/10.1111/%28ISSN%291467-9469.50thanniversary) corroborate Sture Holm, 6(2):65--70 and the stable item link. Keep the stable URL; the attempted Crossref DOI lookup was unsuccessful.
- **Ben-Hur et al. (2002):** [the original PSB PDF](https://psb.stanford.edu/psb-online/proceedings/psb02/benhur.pdf) and the World Scientific Crossref record establish the proceedings citation and date distinction.

## Citation use

The working pool is not a requirement to cite all 38 works. Core stability papers belong in the validation background, direct ADAC precedents in the novelty discussion, mixture/BIC papers beside the model-selection design, and domain sources where their specific task is discussed. Several mixed-type and activity-recognition articles are reading comparators rather than necessary final citations. The quarantined legacy entry must not be copied into the revision.

Before submission, a human author must review citation-to-claim coverage and the mathematical interpretation of the cited methods. Bibliographic matching and this focused literature reading do not replace that review.
