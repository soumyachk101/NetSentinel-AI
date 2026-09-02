# Contributing Guidelines

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. How to Contribute

### Reporting Bugs
- Open an issue with the "bug" label
- Include: PCAP file (if possible), logs, expected vs actual behavior

### Suggesting Features
- Open an issue with the "enhancement" label
- Describe the use case and proposed solution

### Code Contributions
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 2. Code Style

- Python: PEP 8, type hints, docstrings
- Pre-commit hooks with black, flake8, mypy
- All functions must have docstrings
- Complex logic needs comments

---

## 3. Commit Convention

```
feat: add GNN dynamics model
fix: resolve SHAP computation error
docs: update architecture document
test: add unit tests for feature extractor
refactor: simplify state vector construction
```

---

## 4. Pull Request Checklist

- [ ] Code follows style guidelines
- [ ] Self-reviewed the code
- [ ] Added tests for new features
- [ ] Updated documentation
- [ ] All tests pass (`pytest`)
- [ ] Lint passes (`flake8`)
