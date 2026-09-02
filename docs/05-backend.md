# Backend Architecture

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Backend Services

### 1.1 Feature Extraction Service

**Location:** `services/feature_extraction/`

**Responsibilities:**
- Parse PCAP files (Scapy/PyShark)
- Generate NetFlow records (CICFlowMeter)
- Extract flow-level and packet-level features
- Output normalized feature matrix

```python
# services/feature_extraction/extractor.py
from scapy.all import rdpcap, IP, TCP, UDP
import pandas as pd

class FeatureExtractor:
 def extract_from_pcap(self, pcap_path: str) -> pd.DataFrame:
 packets = rdpcap(pcap_path)
 flows = self._aggregate_flows(packets)
 flow_features = self._extract_flow_features(flows)
 packet_features = self._extract_packet_features(packets)
 return self._merge_features(flow_features, packet_features)

 def _extract_flow_features(self, flows) -> pd.DataFrame:
 # Duration, bytes, packets, IAT stats, TCP flags
 ...

 def _extract_packet_features(self, packets) -> pd.DataFrame:
 # TTL, window size, fragments, scan signatures
 ...
```

### 1.2 World Model Service

**Location:** `services/world_model/`

**Responsibilities:**
- State representation (vector / graph)
- Dynamics learning P(S_{t+1} | S_t)
- K-step forward simulation
- MITRE ATT&CK stage classification

```python
# services/world_model/model.py
import torch
import torch.nn as nn
from torch_geometric.nn import GATConv

class LSTMDynamicsModel(nn.Module):
 def __init__(self, state_dim, hidden_dim=128, num_layers=2):
 super().__init__()
 self.lstm = nn.LSTM(state_dim, hidden_dim, num_layers,
 batch_first=True, dropout=0.2)
 self.fc = nn.Linear(hidden_dim, state_dim)

 def forward(self, x):
 # x: [batch, seq_len, state_dim]
 lstm_out, _ = self.lstm(x)
 return self.fc(lstm_out[:, -1, :]) # Predict S_{t+1}

class GNNDynamicsModel(nn.Module):
 def __init__(self, node_dim, edge_dim, hidden_dim=128):
 super().__init__()
 self.gat1 = GATConv(node_dim, hidden_dim, edge_dim=edge_dim)
 self.gat2 = GATConv(hidden_dim, hidden_dim, edge_dim=edge_dim)
 self.lstm = nn.LSTM(hidden_dim, hidden_dim, batch_first=True)
 self.fc = nn.Linear(hidden_dim, node_dim)
```

### 1.3 Prediction Service

**Location:** `services/prediction/`

```python
# services/prediction/forecaster.py
class AttackForecaster:
 def __init__(self, dynamics_model, stage_classifier):
 self.dynamics_model = dynamics_model
 self.stage_classifier = stage_classifier

 def forecast(self, state_history, K=5):
 # K-step forward simulation
 states = [state_history[-1]]
 probs = []
 stages = []

 for k in range(K):
 next_state = self.dynamics_model(torch.stack(states).unsqueeze(0))
 states.append(next_state.squeeze(0))
 prob = self._infiltration_probability(next_state)
 stage = self.stage_classifier(next_state)
 probs.append(prob.item())
 stages.append(stage)

 return {
 "probability_timeline": probs,
 "predicted_stages": stages,
 "final_probability": probs[-1]
 }
```

### 1.4 Explainability Service

**Location:** `services/explainability/`

```python
# services/explainability/shap_explainer.py
import shap

class ExplanationEngine:
 def explain_prediction(self, model, input_features):
 explainer = shap.DeepExplainer(model, background_data)
 shap_values = explainer.shap_values(input_features)
 return {
 "feature_contributions": dict(zip(feature_names, shap_values)),
 "top_positive": sorted_positive[:5],
 "top_negative": sorted_negative[:5]
 }
```

### 1.5 API Layer

```python
# api/main.py - FastAPI application
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse

app = FastAPI(title="NetSentinel AI")

@app.post("/api/v1/analyze")
async def analyze_traffic(file: UploadFile = File(...)):
 # 1. Save uploaded file
 # 2. Extract features (async task)
 # 3. Run world model inference
 # 4. Generate explanations
 # 5. Return structured predictions
 ...

@app.get("/api/v1/predictions/{session_id}")
async def get_predictions(session_id: str):
 ...

@app.get("/api/v1/datasets")
async def list_datasets():
 ...
```

---

## 2. Project Structure

```
netsentinel-ai/
├── services/
│ ├── feature_extraction/ # PCAP/NetFlow parsing, feature engineering
│ │ ├── __init__.py
│ │ ├── extractor.py # Main feature extraction
│ │ ├── flow_features.py # Flow-level feature extraction
│ │ └── packet_features.py # Packet-level feature extraction
│ ├── world_model/ # LSTM, Transformer, GNN models
│ │ ├── __init__.py
│ │ ├── model.py # Model definitions
│ │ ├── lstm_model.py
│ │ ├── transformer_model.py
│ │ └── gnn_model.py
│ ├── prediction/ # K-step forecasting, MITRE mapping
│ │ ├── __init__.py
│ │ ├── forecaster.py # K-step simulation
│ │ └── mitre_mapper.py # ATT&CK stage mapping
│ └── explainability/ # SHAP, attention visualization
│ ├── __init__.py
│ ├── shap_explainer.py
│ └── attention_viz.py
├── api/
│ ├── __init__.py
│ ├── main.py # FastAPI application
│ └── routes/ # API endpoints
├── dashboard/
│ ├── app.py # Streamlit dashboard
│ ├── components/ # Reusable UI components
│ └── pages/ # Dashboard pages
├── training/
│ ├── train.py # Main training script
│ ├── data_prep.py # Dataset preparation
│ └── evaluate.py # Model evaluation
├── configs/
│ ├── train_config.yaml
│ ├── model_config.yaml
│ └── app_config.yaml
├── tests/
│ ├── test_extractor.py
│ ├── test_model.py
│ ├── test_api.py
│ └── test_integration.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```
