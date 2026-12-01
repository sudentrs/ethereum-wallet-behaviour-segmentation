# Data preparation utilities

`data_preparation/` contains the transfer-to-wallet-day preparation utilities.
`features/` contains the wallet-level feature aggregation used before filtering
to the paper cohort. `validation/historical_monthly_code_check.py` supplies the
RPC helper used by the year-end scanner.

The current analysis entry points are under `scripts/`. See
`docs/REPRODUCE_CURRENT_VALIDATION.md` for their inputs and execution order.
