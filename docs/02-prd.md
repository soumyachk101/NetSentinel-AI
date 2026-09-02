# Product Requirements Document (PRD)

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Vision

Build a world-model-based AI system that doesn't just detect attacks — it **predicts** them. By learning the temporal dynamics of network behavior, the system can forecast attacker progression through the kill chain, giving defenders the critical time advantage needed for proactive defense.

---

## 2. Target Users

| User | Needs |
|------|-------|
| SOC Analysts | Early warning of attacks before compromise |
| Network Administrators | Understanding of traffic patterns and anomalies |
| Security Researchers | Benchmark comparisons and model interpretability |
| CII Operators | Proactive defense for critical infrastructure |

---

## 3. Functional Requirements

### FR-1: Data Ingestion
- **FR-1.1**: Accept PCAP files as input
- **FR-1.2**: Accept NetFlow/IPFIX CSV files as input
- **FR-1.3**: Accept live network interface capture (optional)
- **FR-1.4**: Support CIC-IDS2017/2018, UNSW-NB15, CTU-13 formats

### FR-2: Feature Extraction
- **FR-2.1**: Extract flow-level features (20+ features per flow)
- **FR-2.2**: Extract packet-level features (10+ features)
- **FR-2.3**: Output normalized, timestamped feature matrix
- **FR-2.4**: Handle both CSV and raw PCAP input

### FR-3: World Model (Core AI)
- **FR-3.1**: Represent network state as feature vectors or graphs
- **FR-3.2**: Learn P(S_{t+1} | S_t) using sequence models
- **FR-3.3**: Support LSTM, Temporal Transformer, and GNN architectures
- **FR-3.4**: Train on labeled open-source datasets
- **FR-3.5**: Generalize to unseen attack patterns

### FR-4: Attack Forecasting
- **FR-4.1**: K-step forward simulation from current traffic snapshot
- **FR-4.2**: Output infiltration probability score (time-series)
- **FR-4.3**: Predict MITRE ATT&CK stage (Reconnaissance, Initial Access, Lateral Movement, C2, Exfiltration)
- **FR-4.4**: Identify top contributing features for each prediction

### FR-5: Explainability
- **FR-5.1**: SHAP values for feature attribution
- **FR-5.2**: Attention weight visualization for Transformer models
- **FR-5.3**: Human-readable explanation of predictions

### FR-6: Benchmarking
- **FR-6.1**: Compare against logistic regression baseline
- **FR-6.2**: Report F1 score, precision, recall, FPR
- **FR-6.3**: Demonstrate measurable improvement from temporal dynamics learning

### FR-7: Demo Interface
- **FR-7.1**: Accept PCAP or CSV file upload
- **FR-7.2**: Display infiltration probability timeline
- **FR-7.3**: Show flagged flows with attack stage annotations
- **FR-7.4**: Run fully offline (no cloud APIs)

---

## 4. Non-Functional Requirements

| NFR | Description |
|-----|-------------|
| NFR-1 | Model inference must complete within 30s for 10K flows |
| NFR-2 | System must run fully offline without cloud API dependencies |
| NFR-3 | Code must be fully open-source with reproducible training |
| NFR-4 | Architecture must be modular (swappable model components) |
| NFR-5 | All dependencies must have permissive open-source licenses |

---

## 5. Success Metrics

| Metric | Target |
|--------|--------|
| F1 Score | > baseline logistic regression by ≥5% |
| Attack Stage Prediction Accuracy | ≥70% on test set |
| False Positive Rate | <10% |
| Inference Time | <30s for 10K flows |
| Explainability Coverage | 100% of predictions have SHAP/attention output |
| Generalization | Performance within 5% on unseen attack patterns |
