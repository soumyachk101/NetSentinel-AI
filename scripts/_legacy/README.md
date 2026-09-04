# scripts/_legacy — Archived scaffolding scripts

> **Do not use in production. Archived for provenance only.**

These one-shot generator / scaffolding scripts were used during early
dashboard development to emit `dashboard/app.py`. The canonical dashboard
entrypoint is now **`dashboard/app.py`** — edit that instead.

## Archived files

| File | Original location | Purpose |
|------|-------------------|---------|
| `fix_analysis_final.py` | `fix_analysis_final.py` (repo root) | Ad-hoc analysis fix script |
| `write_app_data.py` | `write_app_data.py` (repo root) | Generated dashboard data layer |
| `write_app_directly.py` | `write_app_directly.py` (repo root) | Generated `dashboard/app.py` directly |
| `write_app.py` | `dashboard/write_app.py` | Generated dashboard `app.py` (v1) |
| `write_app_fixed.py` | `dashboard/write_app_fixed.py` | Fixed variant of the generator |
| `write_app_explicit.py` | `dashboard/write_app_explicit.py` | Explicit-path variant of the generator |
| `app_original.py` | `dashboard/app_original.py` | Empty (0-byte) placeholder, kept for history |

## Why archived?

Root-level `*.py` strays and `dashboard/write_app*.py` duplicates break the
senior-dev folder contract (source lives in `api/`, `services/`,
`training/`, `worker/`, `dashboard/`; one-shot tooling lives in
`scripts/`). They were moved here with `git mv` to preserve history while
keeping the tree clean.

## Rule

No imports may reference `scripts._legacy`. Nothing here is executed by CI,
Docker, or the Makefile.
