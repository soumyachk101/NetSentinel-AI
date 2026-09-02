# Database Schema & Data Design

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Recommended Data Architecture

```
┌─────────────────────────────────────────────────────────┐
│ Ingestion Layer │
│ NetFlow/IPFIX Exporters │
│ └──────────────┼────────────────┘ │
│ ▼ │
│ ┌──────────┐ ┌──────────────┐ ┌─────────────┐ │
│ │ Kafka / │ │ ClickHouse │ │ Redis │ │
│ │Redpanda │ │(flows,meta) │ │(hot cache) │ │
│ │(queue) │ │ │ │ │ │
│ └────┬─────┘ └──────┬──────┘ └──────┬──────┘ │
│ │ │ │
│ ▼ ▼ ▼ │
│ ┌──────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ ML │ │ PostgreSQL │ │ Elasticsearch│ │
│ │ Worker │ │(metadata, │ │(alert logs, │ │
│ │ │ │ │ MITRE, │ │ search) │ │
│ │predict│ │ models) │ │ │ │
│ └────┬─────┘ └──────────────┘ └──────────────┘ │
│ ▼ │
│ ┌──────────────┐ │
│ │ S3 / MinIO │ │
│ │(PCAP archive)│ │
│ └──────────────┘ │
└──────────────────────────────────────────────────────────┘
```

**Technology choices:**
- **ClickHouse**: Primary columnar store for flow data (2-10x compression, 1M+ rows/sec ingestion)
- **PostgreSQL (vanilla)**: MITRE ATT&CK mappings, model registry, alerts, predictions
- **Redis**: Real-time cache (5-min sliding window), prediction hot cache, alert dedup, pub/sub
- **Kafka/Redpanda**: Durable ingestion buffer between collectors and storage
- **Elasticsearch (optional)**: Full-text search on alert descriptions, forensic notes

> **Note**: For the SIH submission, you can simplify to PostgreSQL + TimescaleDB or PostgreSQL + Redis. The ClickHouse/Kafka stack is for production-scale deployment.

---

## 2. Flow-Level Features Schema (31 features)

```sql
CREATE TABLE flow_records (
 -- Basic flow identification
 flow_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 timestamp TIMESTAMPTZ NOT NULL,
 time_window INTEGER DEFAULT 60, -- seconds

 -- Flow identification
 src_ip INET NOT NULL,
 dst_ip INET NOT NULL,
 src_port INTEGER,
 dst_port INTEGER,
 protocol INTEGER, -- 6=TCP, 17=UDP

 -- Flow metrics
 flow_duration FLOAT,
 total_fwd_packets INTEGER,
 total_bwd_packets INTEGER,
 total_fwd_bytes BIGINT,
 total_bwd_bytes BIGINT,
 flow_bytes_per_sec FLOAT,
 flow_packets_per_sec FLOAT,

 -- Inter-arrival time statistics
 fwd_iat_mean FLOAT,
 fwd_iat_std FLOAT,
 fwd_iat_max FLOAT,
 fwd_iat_min FLOAT,
 bwd_iat_mean FLOAT,
 bwd_iat_std FLOAT,

 -- TCP flags (bitmask distribution)
 flag_syn_count INTEGER,
 flag_ack_count INTEGER,
 flag_fin_count INTEGER,
 flag_rst_count INTEGER,
 flag_psh_count INTEGER,
 flag_urg_count INTEGER,

 -- Derived features
 active_mean FLOAT,
 idle_mean FLOAT,
 fwd_avg_bytes_per_pkt FLOAT,
 bwd_avg_bytes_per_pkt FLOAT,

 -- Label
 label VARCHAR(50),
 dataset_source VARCHAR(100)
);
```

## 3. Packet-Level Features Schema (15 features)

```sql
CREATE TABLE packet_features (
 packet_group_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 flow_id UUID REFERENCES flow_records(flow_id),

 -- TTL analysis
 ttl_mean FLOAT,
 ttl_std FLOAT,
 ttl_min INTEGER,
 ttl_max INTEGER,

 -- TCP window analysis
 tcp_window_mean FLOAT,
 tcp_window_std FLOAT,

 -- Fragmentation
 fragment_count INTEGER DEFAULT 0,
 fragment_flag_set BOOLEAN DEFAULT FALSE,

 -- Payload analysis
 avg_payload_size FLOAT,
 payload_size_std FLOAT,
 payload_size_max INTEGER,
 payload_entropy FLOAT, -- Shannon entropy of payload

 -- Behavioral features
 retransmission_count INTEGER DEFAULT 0,
 duplicate_ack_count INTEGER DEFAULT 0,
 port_scan_score FLOAT DEFAULT 0.0 -- 0-1 detection score
);
```

## 4. State Vector (32-dimensional)

```python
state_vector = [
 # Aggregated flow statistics (window-level)
 n_active_flows, # 0
 n_new_flows, # 1
 n_closed_flows, # 2
 mean_flow_duration, # 3
 std_flow_duration, # 4
 mean_bytes_per_flow, # 5
 std_bytes_per_flow, # 6
 mean_packets_per_flow, # 7
 std_packets_per_flow, # 8
 total_bytes, # 9
 total_packets, # 10
 bytes_per_sec, # 11
 packets_per_sec, # 12
 # TCP flag distributions (normalized counts)
 syn_ratio, # 13
 ack_ratio, # 14
 fin_ratio, # 15
 rst_ratio, # 16
 psh_ratio, # 17
 # Behavioral scores
 port_scan_score, # 18
 syn_flood_score, # 19
 ack_flood_score, # 20
 retransmission_rate, # 21
 # Connection patterns
 unique_src_ips, # 22
 unique_dst_ips, # 23
 new_connections_per_sec, # 24
 failed_connections_ratio, # 25
 # Packet-level aggregated
 mean_ttl, # 26
 std_ttl, # 27
 mean_tcp_window, # 28
 avg_payload_size, # 29
 payload_entropy_mean, # 30
 dst_port_entropy, # 31
] # 32-dimensional state vector
```

## 5. Predictions Table

```sql
CREATE TABLE predictions (
 prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 session_id UUID NOT NULL,
 timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 time_window_start TIMESTAMPTZ NOT NULL,
 time_window_end TIMESTAMPTZ NOT NULL,
 infiltration_prob FLOAT NOT NULL,
 predicted_stage VARCHAR(50) NOT NULL,
 mitre_techniques TEXT[],
 top_features JSONB,
 explanation JSONB
);

CREATE INDEX idx_predictions_session ON predictions(session_id);
CREATE INDEX idx_predictions_timestamp ON predictions(timestamp);
```

## 6. Sessions Table

```sql
CREATE TABLE sessions (
 session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 filename VARCHAR(255),
 file_size_bytes BIGINT,
 total_flows INTEGER,
 model_version VARCHAR(50),
 status VARCHAR(20) -- processing, completed, failed
);
```

## 7. MITRE ATT&CK Mapping

```python
ATTACK_STAGE_MAPPING = {
 "normal": {
 "stage": 0,
 "mitre_tactics": [],
 "indicators": ["low_port_scan_score", "normal_flow_patterns"]
 },
 "reconnaissance": {
 "stage": 1,
 "mitre_tactics": ["TA0043 - Reconnaissance"],
 "techniques": ["T1595", "T1592", "T1590"],
 "indicators": ["high_port_scan_score", "sequential_port_access", "high_unique_dst_ips"]
 },
 "initial_access": {
 "stage": 2,
 "mitre_tactics": ["TA0001 - Initial Access"],
 "techniques": ["T1190", "T1566", "T1133"],
 "indicators": ["exploit_payload_patterns", "unusual_port_combinations"]
 },
 "lateral_movement": {
 "stage": 3,
 "mitre_tactics": ["TA0008 - Lateral Movement"],
 "techniques": ["T1021", "T1087", "T1047"],
 "indicators": ["new_internal_connections", "passwd_hash_transfer_patterns"]
 },
 "command_and_control": {
 "stage": 4,
 "mitre_tactics": ["TA0011 - Command and Control"],
 "techniques": ["T1071", "T1105", "T1095"],
 "indicators": ["beacon_patterns", "unusual_dns_queries"]
 },
 "exfiltration": {
 "stage": 5,
 "mitre_tactics": ["TA0010 - Exfiltration"],
 "techniques": ["T1041", "T1567", "T1048"],
 "indicators": ["high_outbound_bytes", "large_file_transfer_patterns"]
 },
}
```

## 8. PostgreSQL: MITRE ATT&CK Reference Tables

```sql
-- MITRE Tactics (14 enterprise tactics)
CREATE TABLE mitre_tactics (
 tactic_id TEXT PRIMARY KEY, -- 'TA0001'
 tactic_name TEXT NOT NULL, -- 'Initial Access'
 tactic_ref TEXT, -- External reference URL
 created_at TIMESTAMPTZ DEFAULT NOW()
);

-- MITRE Techniques
CREATE TABLE mitre_techniques (
 technique_id TEXT PRIMARY KEY, -- 'T1566'
 technique_name TEXT NOT NULL, -- 'Phishing'
 tactic_id TEXT REFERENCES mitre_tactics(tactic_id),
 description TEXT,
 detection_guidance TEXT,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

-- MITRE Sub-techniques
CREATE TABLE mitre_subtechniques (
 subtechnique_id TEXT PRIMARY KEY, -- 'T1566.001'
 technique_id TEXT REFERENCES mitre_techniques(technique_id),
 subtechnique_name TEXT NOT NULL,
 description TEXT
);

-- Attack Pattern Rules (maps flow features to MITRE techniques)
CREATE TABLE attack_pattern_rules (
 rule_id SERIAL PRIMARY KEY,
 rule_name TEXT NOT NULL,
 technique_id TEXT REFERENCES mitre_techniques(technique_id),
 condition JSONB NOT NULL, -- {"dst_port": 22, "bytes_ratio": {"$gt": 0.9}}
 condition_description TEXT,
 severity TEXT CHECK (severity IN ('low', 'medium', 'high', 'critical')),
 enabled BOOLEAN DEFAULT TRUE,
 created_by TEXT,
 created_at TIMESTAMPTZ DEFAULT NOW(),
 updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_attack_patterns_technique ON attack_pattern_rules(technique_id) WHERE enabled = true;
```

## 9. PostgreSQL: Model Registry & Alerts

```sql
-- ML Model Registry
CREATE TABLE ml_models (
 model_id SERIAL PRIMARY KEY,
 model_name TEXT NOT NULL,
 model_version TEXT NOT NULL,
 model_type TEXT NOT NULL, -- 'lstm', 'transformer', 'gnn'
 framework TEXT, -- 'pytorch', 'tensorflow'
 artifact_path TEXT NOT NULL,
 artifact_sha256 FIXEDSTRING(64),
 training_data_start TIMESTAMPTZ,
 training_data_end TIMESTAMPTZ,
 training_samples BIGINT,
 features_used JSONB,
 hyperparameters JSONB,
 precision FLOAT4,
 recall FLOAT4,
 f1_score FLOAT4,
 auc_roc FLOAT4,
 status TEXT CHECK (status IN ('training', 'staging', 'production', 'archived')),
 promoted_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_ml_models_name_version ON ml_models(model_name, model_version);

-- Predictions
CREATE TABLE predictions (
 prediction_id BIGSERIAL PRIMARY KEY,
 model_id INT REFERENCES ml_models(model_id),
 session_id UUID,
 predicted_class TEXT, -- 'normal', 'anomaly', 'attack'
 anomaly_score FLOAT4, -- 0.0 to 1.0
 confidence FLOAT4,
 attack_type TEXT, -- 'port_scan', 'brute_force', 'ddos', 'exfil', 'c2'
 technique_id TEXT, -- MITRE ATT&CK technique ID
 subtechnique_id TEXT,
 src_ip INET,
 dst_ip INET,
 dst_port INT,
 ts TIMESTAMPTZ,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_predictions_ts ON predictions(ts DESC, anomaly_score DESC);
CREATE INDEX idx_predictions_anomalies ON predictions(ts DESC) WHERE predicted_class != 'normal';

-- Alerts
CREATE TABLE alerts (
 alert_id BIGSERIAL PRIMARY KEY,
 prediction_id BIGINT REFERENCES predictions(prediction_id),
 severity TEXT CHECK (severity IN ('low', 'medium', 'high', 'critical')) DEFAULT 'medium',
 alert_type TEXT, -- 'anomaly', 'rule_match', 'correlation'
 title TEXT NOT NULL,
 description TEXT,
 src_ip INET,
 dst_ip INET,
 dst_port INT,
 technique_id TEXT,
 mitre_tactic TEXT,
 kill_chain_phase TEXT,
 status TEXT CHECK (status IN ('open', 'investigating', 'resolved', 'false_positive')) DEFAULT 'open',
 assigned_to TEXT,
 resolution_notes TEXT,
 first_seen TIMESTAMPTZ NOT NULL,
 last_seen TIMESTAMPTZ NOT NULL,
 alert_count INT DEFAULT 1,
 created_at TIMESTAMPTZ DEFAULT NOW(),
 updated_at TIMESTAMPTZ DEFAULT NOW(),
 resolved_at TIMESTAMPTZ
);

CREATE INDEX idx_alerts_status_severity ON alerts(status, severity DESC) WHERE status != 'resolved';
CREATE INDEX idx_alerts_ts ON alerts(first_seen DESC);
```

## 8. File Storage Structure

```
uploads/
├── raw/ # Original uploaded files
│ ├── {session_id}_original.pcap
│ └── {session_id}_flows.csv
├── processed/ # Extracted features
│ ├── {session_id}_features.csv
│ └── {session_id}_features.parquet
└── results/ # Model outputs
 ├── {session_id}_predictions.json
 └── {session_id}_explanations.json

models/
├── lstm_dynamics.pt
├── transformer_dynamics.pt
├── gnn_dynamics.pt
├── stage_classifier.pt
├── scaler.pkl # Feature normalization
└── config.yaml
```

## 9. Redis Cache Schema

```
Key patterns:
 session:{session_id}:status → "processing" | "completed" | "failed"
 session:{session_id}:result → JSON prediction result (cached)
 session:{session_id}:progress → "Feature extraction: 45%"
 task:{task_id}:status → Celery task status
```
