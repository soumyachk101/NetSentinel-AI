---
name: Bug report
about: Report a reproducible NetSentinel AI bug
title: "[BUG] "
labels: bug
assignees: ""
---

## Description

A clear, concise description of the bug.

## Environment

- NetSentinel version / commit: <!-- e.g. 1.0.0 / abc1234 -->
- Python version: <!-- e.g. 3.11.6 -->
- OS: <!-- e.g. Ubuntu 22.04 / macOS 14 -->
- Deployment: <!-- docker-compose / local venv / dashboard-only -->
- Dataset (if applicable): <!-- CIC-IDS2017 / UNSW-NB15 / custom PCAP -->

## PCAP / input data

<!-- Attach or link the PCAP / CSV that triggers the bug, or describe how to
reproduce the input with scripts/generate_sample_data.py. Redact sensitive
payloads before uploading. -->

- File: <!-- e.g. test_data/sample.pcap or link -->
- Command used to ingest: <!-- e.g. POST /api/v1/analyze ... -->

## Steps to reproduce

1.
2.
3.

## Expected behavior

What you expected to happen.

## Actual behavior

What actually happened.

## Logs

<!-- Paste relevant logs: uvicorn / celery worker / streamlit output.
Wrap in triple backticks. -->

```text
<paste logs here>
```

## Additional context

Screenshots, SHAP plots, forecast payloads, or anything else that helps.
