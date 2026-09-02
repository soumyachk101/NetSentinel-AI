# Testing Strategy

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Test Plan

### 1.1 Unit Tests

**Feature Extraction:**
- Test PCAP parsing with known packets
- Test flow feature extraction accuracy
- Test packet feature extraction
- Test normalization pipeline
- Test edge cases (empty PCAP, malformed packets)

**World Model:**
- Test state vector construction
- Test LSTM forward pass
- Test Transformer forward pass
- Test GNN forward pass
- Test K-step simulation
- Test state transition accuracy

**Prediction:**
- Test infiltration probability computation
- Test MITRE ATT&CK stage mapping
- Test threshold classification

**Explainability:**
- Test SHAP value computation
- Test attention weight extraction
- Test explanation generation

### 1.2 Integration Tests

**End-to-End Pipeline:**
- Upload PCAP → Features → Predictions → Results
- Test with CIC-IDS2017 dataset
- Test with CIC-IDS2018 dataset
- Test with UNSW-NB15 dataset
- Test with CTU-13 dataset

**API Tests:**
- POST /api/v1/analyze
- GET /api/v1/status/{session_id}
- GET /api/v1/results/{session_id}
- Error handling (invalid files, server errors)

### 1.3 Model Evaluation Tests

**Benchmark Comparison:**
- Compare world model vs logistic regression baseline
- Metrics: F1, Precision, Recall, FPR, ROC-AUC

**Generalization Tests:**
- Train on CIC-IDS2017, test on CIC-IDS2018
- Train on known attacks, test on unseen attacks

**Ablation Studies:**
- LSTM vs Transformer vs GNN
- Flow-only vs Flow+Packet features
- Different time window sizes
- Different K-step horizons

---

## 2. Test Data

```
test_data/
├── cicids2017_sample.pcap # 10K flows
├── cicids2018_sample.pcap # 10K flows
├── unsw_nb15_sample.csv # 10K flows
├── ctu13_sample.pcap # Botnet traffic
├── benign_traffic.pcap # Normal traffic baseline
└── edge_cases/
 ├── empty.pcap
 ├── single_flow.pcap
 └── malformed.pcap
```

---

## 3. Performance Tests

| Test | Metric | Target |
|------|--------|--------|
| Feature extraction speed | flows/sec | ≥5000 |
| Model inference speed | flows/sec | ≥1000 |
| End-to-end latency | seconds per 10K flows | <60 |
| Memory usage | MB | <4096 |
| Concurrent uploads | simultaneous files | ≥3 |
| Database write throughput | flows/sec | ≥10000 |
