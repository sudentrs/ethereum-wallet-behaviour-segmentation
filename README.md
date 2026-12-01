# Ethereum Wallet Segmentation Through Layered Behavioural Validation

Code, manuscript sources and result tables for the analysis of ERC-20 activity
in 2022. The study uses 2,508,997 addresses with empty code at Ethereum block
16,308,189 and compares annual wallet segments with network and temporal data.

## Paper

- [Main paper](paper/main.pdf)
- [Supplementary methods and tables](paper/Supplementary_Material.pdf)
- [LaTeX sources](overleaf/)
- [Result tables and analysis records](results/)
- [Reproduction guide](docs/REPRODUCE_CURRENT_VALIDATION.md)

## Analysis

The annual models compare K2–K6 using sixteen count, activity and direction
features. The accompanying analyses cover training subsets, feature families,
alternative estimators, activity-controlled network comparisons, monthly
participation and daily time/frequency signals.

## Check the results

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m scripts.verify_paper
```

These checks use the frozen results in this repository. Re-running the
analyses also requires the input data and derived matrices described in the
[reproduction guide](docs/REPRODUCE_CURRENT_VALIDATION.md).

## Data and code

Source data: [ERC-20 Trading 2022, Harvard Dataverse](https://doi.org/10.7910/DVN/5P82QC).
The result index records the SHA-256 hashes of the retained analysis files.
Recorded run settings and producer hashes are preserved as analytical provenance.
See [Analysis records](docs/ANALYSIS_RECORDS.md) for the directory layout.
