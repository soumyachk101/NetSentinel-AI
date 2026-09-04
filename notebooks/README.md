# notebooks/ — Exploratory analysis

Lightweight EDA scripts/notebooks. Heavy `.ipynb` outputs are not committed
(`.gitignore` covers `.ipynb_checkpoints/`); prefer small `.py` scripts that
reproduce the figures.

## Contents

- `00_eda.py` — minimal EDA: loads `test_data/eda_sample.csv` (falls back to
  `data/processed/sample.csv`, then to synthetic data), prints shape / label
  mix / descriptives, and writes `assets/eda_preview.png` if matplotlib is
  available. Run with:

```bash
python notebooks/00_eda.py
```

- `00_eda.ipynb` (optional) — notebook twin of `00_eda.py` for interactive
  judging demos. Not required; create from `00_eda.py` cells if needed.
