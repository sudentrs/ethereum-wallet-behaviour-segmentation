# Manuscript sources

`main.tex` is the main manuscript. `supplementary.tex` contains the supplementary
methods and twelve tables. Compile each source with XeLaTeX or Tectonic.
`main.tex` contains its bibliography, so no BibTeX step is needed.

Keep `IEEEtran.cls` and `figures_current/` alongside the sources when uploading
to Overleaf. The framework is the original 5088 × 2478 PNG export. The second
figure is a vector PDF generated from the annual/signal overlap table.

Author order: Sena Kahya, Sude Tiras, Selim S. Balcisoy. The main paper places the
shared affiliation below the author names. Correspondence details are entered
in the submission portal.

Run `python -m scripts.verify_paper` from the repository root to check the result
hashes, numerical summaries and manuscript references. This check does not
rewrite the manuscript. To rebuild the vector heatmap, run
`python scripts/render_signal_cross_representation.py`.
