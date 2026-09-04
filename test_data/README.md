# test_data/ — Sample fixtures for tests & demos

Small, committed fixtures used by `tests/` and the dashboard demo mode.
Large binaries (full PCAPs, full CSVs) are **not** committed — generate them
with `scripts/generate_sample_data.py` or download via
`scripts/download_datasets.py`.

## Expected files (9)

```text
test_data/
├── sample_flows.csv        # 1k synthetic flows (normal/attack mix)
├── sample_packets.csv      # packet-level aggregates matching sample_flows
├── sample_labels.csv       # MITRE 6-stage labels for sample_flows
├── eda_sample.csv          # small slice for notebooks/00_eda.py
├── unseen_flows.csv        # holdout flows for forecasting_demo
├── unseen_labels.csv       # holdout labels
├── empty_flows.csv         # edge case: header-only, 0 rows
├── single_flow.csv         # edge case: exactly 1 flow
└── malformed_flows.csv     # edge case: bad dtypes / NaNs for parser tests
```

## Regenerating the base fixture

```bash
python scripts/generate_sample_data.py  # writes data/processed/sample.csv
# then slice/copy into the files above as needed
```

Keep every file < 1 MB so pre-commit `check-added-large-files` stays green.
