# Application Flow & User Journey

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. High-Level Application Flow

```
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│ Upload │────▶│ Feature │────▶│ World │────▶│ Results │
│ PCAP/ │ │ Extract │ │ Model │ │ & │
│ CSV │ │ Pipeline │ │ Inference │ │ Display │
└──────────┘ └──────────┘ └──────────┘ └──────────┘
```

---

## 2. Detailed Flow Steps

### Step 1: File Upload
**User Action:** Upload a PCAP file or NetFlow CSV
**System Response:**
- Validate file format and size (max 500MB)
- Generate session ID (UUID)
- Store file in `uploads/raw/` directory
- Show progress indicator with estimated time

### Step 2: Feature Extraction (Background Task)
**System Processing:**
1. Parse PCAP using Scapy
2. Generate flow records
3. Extract flow-level features (CICFlowMeter logic)
4. Extract packet-level features (Scapy analysis)
5. Normalize features (using pre-trained scaler)
6. Create time-windowed sequences (60s windows)
7. Save to `uploads/processed/`

**Progress:**
```
[████████████████████████████████████████] 100%
Feature extraction complete: 15,247 flows extracted
```

### Step 3: World Model Inference
**System Processing:**
1. Convert features to state vectors
2. Option A: Build graph representation (for GNN)
3. Run K-step forward simulation (K=5)
4. Compute infiltration probability timeline
5. Map to MITRE ATT&CK stages
6. Store predictions in database

**Progress:**
```
[████████████████████████████████████████] 100%
Prediction complete: 5 time steps forecasted
Threat Level: HIGH (87% infiltration probability)
Predicted Stage: Lateral Movement (TA0008)
MITRE Techniques: T1021, T1087
```

### Step 4: Explainability
**System Processing:**
1. Run SHAP DeepExplainer on the model
2. Compute feature contributions for each prediction
3. Extract attention weights (if Transformer model)
4. Generate human-readable explanation

**Output:**
```
Top Contributing Features:
 1. new_connections_rate → +34% risk increase
 2. port_scan_score → +28% risk increase
 3. retransmission_rate → +15% risk increase
 4. rst_flag_ratio → +8% risk increase
 5. dst_port_entropy → +5% risk increase

Explanation: "High rate of new connections combined with
port scanning behavior and elevated retransmission rate
indicates active lateral movement (MITRE T1021)."
```

### Step 5: Dashboard Display
**User sees:**
- Threat level gauge (color-coded circular indicator)
- Network topology with risk-colored nodes
- Infiltration probability timeline (time-series chart)
- MITRE ATT&CK stage indicator
- Feature importance chart (SHAP bar chart)
- Flagged flows table (sorted by risk)

---

## 3. State Machine

```
States:
 IDLE → (file uploaded) → PROCESSING
 PROCESSING → (extraction done) → MODEL_INFERENCE
 MODEL_INFERENCE → (prediction done) → EXPLAINABILITY
 EXPLAINABILITY → (explanation done) → COMPLETED
 COMPLETED → (new file) → PROCESSING
 ANY → (error) → FAILED
 FAILED → (retry) → PROCESSING
```

---

## 4. API Flow

```
POST /api/v1/analyze
 │
 ├── Validate file (size, format)
 ├── Create session (UUID)
 ├── Queue extraction task (Celery)
 │ └── Returns: {session_id, status: "queued"}
 │
 │ [Background: Feature Extraction → Model Inference → Explainability]
 │
 ├── GET /api/v1/status/{session_id}
 │ └── Returns: {status, progress, current_step}
 │
 └── GET /api/v1/results/{session_id}
 └── Returns: {predictions, explanations, timeline}
```

---

## 5. Error Handling

| Error | Cause | Handling |
|-------|-------|----------|
| Invalid file format | Non-PCAP/CSV upload | Show error, request valid file |
| File too large | >500MB | Show warning, suggest splitting |
| Feature extraction fails | Corrupt PCAP | Log error, return FAILED status |
| Model inference timeout | Very large file | Process in batches, show progress |
| Model not loaded | Missing weights file | Show error, suggest training |
| Database connection lost | DB down | Queue predictions in Redis, retry |
