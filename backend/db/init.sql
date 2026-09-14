-- =============================================================================
-- NetSentinel AI — Database Initialization Script
-- Matches docs/06-schema.md
-- =============================================================================

-- ---- Extensions ----
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- =============================================================================
-- Section 2: Flow-Level Features (from 06-schema.md section 2)
-- =============================================================================
CREATE TABLE IF NOT EXISTS flow_records (
 flow_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 timestamp TIMESTAMPTZ NOT NULL,
 time_window INTEGER DEFAULT 60,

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

-- Convert to hypertable
SELECT create_hypertable('flow_records', 'timestamp', if_not_exists => TRUE);

-- Indexes for flow_records
CREATE INDEX IF NOT EXISTS idx_flow_records_timestamp ON flow_records(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_flow_records_src_ip ON flow_records(src_ip);
CREATE INDEX IF NOT EXISTS idx_flow_records_dst_ip ON flow_records(dst_ip);
CREATE INDEX IF NOT EXISTS idx_flow_records_label ON flow_records(label);


-- =============================================================================
-- Section 3: Packet-Level Features (from 06-schema.md section 3)
-- =============================================================================
CREATE TABLE IF NOT EXISTS packet_features (
 packet_group_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 flow_id UUID REFERENCES flow_records(flow_id) ON DELETE CASCADE,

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
 payload_entropy FLOAT,

 -- Behavioral features
 retransmission_count INTEGER DEFAULT 0,
 duplicate_ack_count INTEGER DEFAULT 0,
 port_scan_score FLOAT DEFAULT 0.0
);

-- packet_features is plain table (no time col)
-- NOTE: packet_features has no timestamp column, so it must NOT be a
-- TimescaleDB hypertable (create_hypertable requires a time column).
-- Kept as a plain table with FK to flow_records + index below.

CREATE INDEX IF NOT EXISTS idx_packet_features_flow_id ON packet_features(flow_id);


-- =============================================================================
-- Section 5: Predictions (from 06-schema.md section 5)
-- =============================================================================
CREATE TABLE IF NOT EXISTS predictions (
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

CREATE INDEX IF NOT EXISTS idx_predictions_session ON predictions(session_id);
CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON predictions(timestamp DESC);


-- =============================================================================
-- Section 6: Sessions (from 06-schema.md section 6)
-- =============================================================================
CREATE TABLE IF NOT EXISTS sessions (
 session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 filename VARCHAR(255),
 file_size_bytes BIGINT,
 total_flows INTEGER,
 model_version VARCHAR(50),
 status VARCHAR(20) -- processing, completed, failed
);

CREATE INDEX IF NOT EXISTS idx_sessions_created_at ON sessions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status);


-- =============================================================================
-- Section 8: MITRE ATT&CK Reference Tables (from 06-schema.md section 8)
-- =============================================================================

-- MITRE Tactics (14 enterprise tactics)
CREATE TABLE IF NOT EXISTS mitre_tactics (
 tactic_id TEXT PRIMARY KEY,
 tactic_name TEXT NOT NULL,
 tactic_ref TEXT,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

-- MITRE Techniques
CREATE TABLE IF NOT EXISTS mitre_techniques (
 technique_id TEXT PRIMARY KEY,
 technique_name TEXT NOT NULL,
 tactic_id TEXT REFERENCES mitre_tactics(tactic_id),
 description TEXT,
 detection_guidance TEXT,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_mitre_techniques_tactic ON mitre_techniques(tactic_id);

-- MITRE Sub-techniques
CREATE TABLE IF NOT EXISTS mitre_subtechniques (
 subtechnique_id TEXT PRIMARY KEY,
 technique_id TEXT REFERENCES mitre_techniques(technique_id),
 subtechnique_name TEXT NOT NULL,
 description TEXT
);

CREATE INDEX IF NOT EXISTS idx_mitre_subtechniques_technique ON mitre_subtechniques(technique_id);

-- Attack Pattern Rules
CREATE TABLE IF NOT EXISTS attack_pattern_rules (
 rule_id SERIAL PRIMARY KEY,
 rule_name TEXT NOT NULL,
 technique_id TEXT REFERENCES mitre_techniques(technique_id),
 condition JSONB NOT NULL,
 condition_description TEXT,
 severity TEXT CHECK (severity IN ('low', 'medium', 'high', 'critical')),
 enabled BOOLEAN DEFAULT TRUE,
 created_by TEXT,
 created_at TIMESTAMPTZ DEFAULT NOW(),
 updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_attack_patterns_technique ON attack_pattern_rules(technique_id) WHERE enabled = true;


-- =============================================================================
-- Section 9: Model Registry & Alerts (from 06-schema.md section 9)
-- =============================================================================

-- ML Model Registry
CREATE TABLE IF NOT EXISTS ml_models (
 model_id SERIAL PRIMARY KEY,
 model_name TEXT NOT NULL,
 model_version TEXT NOT NULL,
 model_type TEXT NOT NULL, -- 'lstm', 'transformer', 'gnn'
 framework TEXT,
 artifact_path TEXT NOT NULL,
 artifact_sha256 TEXT,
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

CREATE UNIQUE INDEX IF NOT EXISTS idx_ml_models_name_version ON ml_models(model_name, model_version);

-- Predictions (comprehensive, from section 9)
-- NOTE: named `ml_predictions` (not `predictions`) to avoid collision with
-- the §5 `predictions` table (per-session time-window infiltration results).
-- `ml_predictions` stores per-model registry-linked anomaly classifications;
-- `alerts.prediction_id` FK points here (BIGINT), whereas the §5 alerts-style
-- API flow uses the UUID `predictions` table. Keep both names distinct.
CREATE TABLE IF NOT EXISTS ml_predictions (
 prediction_id BIGSERIAL PRIMARY KEY,
 model_id INT REFERENCES ml_models(model_id),
 session_id UUID,
 predicted_class TEXT, -- 'normal', 'anomaly', 'attack'
 anomaly_score FLOAT4, -- 0.0 to 1.0
 confidence FLOAT4,
 attack_type TEXT, -- 'port_scan', 'brute_force', 'ddos', 'exfil', 'c2'
 technique_id TEXT,
 subtechnique_id TEXT,
 src_ip INET,
 dst_ip INET,
 dst_port INT,
 ts TIMESTAMPTZ,
 created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ml_predictions_ts ON ml_predictions(ts DESC, anomaly_score DESC);
CREATE INDEX IF NOT EXISTS idx_ml_predictions_anomalies ON ml_predictions(ts DESC) WHERE predicted_class != 'normal';

-- Alerts
CREATE TABLE IF NOT EXISTS alerts (
 alert_id BIGSERIAL PRIMARY KEY,
 prediction_id BIGINT REFERENCES ml_predictions(prediction_id),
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

CREATE INDEX IF NOT EXISTS idx_alerts_status_severity ON alerts(status, severity DESC) WHERE status != 'resolved';
CREATE INDEX IF NOT EXISTS idx_alerts_ts ON alerts(first_seen DESC);


-- =============================================================================
-- Sample Data: MITRE ATT&CK Reference Tables
-- =============================================================================

-- Tactics
INSERT INTO mitre_tactics (tactic_id, tactic_name, tactic_ref) VALUES
 ('TA0001', 'Initial Access', 'https://attack.mitre.org/tactics/TA0001/'),
 ('TA0002', 'Execution', 'https://attack.mitre.org/tactics/TA0002/'),
 ('TA0003', 'Persistence', 'https://attack.mitre.org/tactics/TA0003/'),
 ('TA0004', 'Privilege Escalation', 'https://attack.mitre.org/tactics/TA0004/'),
 ('TA0005', 'Defense Evasion', 'https://attack.mitre.org/tactics/TA0005/'),
 ('TA0006', 'Credential Access', 'https://attack.mitre.org/tactics/TA0006/'),
 ('TA0007', 'Discovery', 'https://attack.mitre.org/tactics/TA0007/'),
 ('TA0008', 'Lateral Movement', 'https://attack.mitre.org/tactics/TA0008/'),
 ('TA0009', 'Collection', 'https://attack.mitre.org/tactics/TA0009/'),
 ('TA0010', 'Exfiltration', 'https://attack.mitre.org/tactics/TA0010/'),
 ('TA0011', 'Command and Control', 'https://attack.mitre.org/tactics/TA0011/'),
 ('TA0040', 'Impact', 'https://attack.mitre.org/tactics/TA0040/'),
 ('TA0042', 'Resource Development', 'https://attack.mitre.org/tactics/TA0042/'),
 ('TA0043', 'Reconnaissance', 'https://attack.mitre.org/tactics/TA0043/')
ON CONFLICT (tactic_id) DO NOTHING;

-- Techniques
INSERT INTO mitre_techniques (technique_id, technique_name, tactic_id, description) VALUES
 ('T1595', 'Active Scanning', 'TA0043', 'Adversaries may execute active reconnaissance scans to gather information'),
 ('T1590', 'Gather Victim Network Information', 'TA0043', 'Adversaries may gather information about the victim network'),
 ('T1190', 'Exploit Public-Facing Application', 'TA0001', 'Adversaries may attempt to exploit vulnerabilities in public-facing applications'),
 ('T1566', 'Phishing', 'TA0001', 'Adversaries may send phishing messages to gain access to victim systems'),
 ('T1133', 'External Remote Services', 'TA0001', 'Adversaries may use external remote services for initial access'),
 ('T1021', 'Remote Services', 'TA0008', 'Adversaries may use remote services to move through the environment'),
 ('T1087', 'Account Discovery', 'TA0008', 'Adversaries may attempt to get a listing of accounts on the system'),
 ('T1047', 'Windows Management Instrumentation', 'TA0008', 'Adversaries may use WMI for lateral movement'),
 ('T1071', 'Application Layer Protocol', 'TA0011', 'Adversaries may use application layer protocols for C2'),
 ('T1105', 'Ingress Tool Transfer', 'TA0011', 'Adversaries may transfer tools or files to a compromised system'),
 ('T1095', 'Non-Application Layer Protocol', 'TA0011', 'Adversaries may use non-application layer protocols for C2'),
 ('T1041', 'Exfiltration Over C2 Channel', 'TA0010', 'Adversaries may exfiltrate data over the C2 channel'),
 ('T1567', 'Exfiltration Over Web Service', 'TA0010', 'Adversaries may exfiltrate data using web services'),
 ('T1048', 'Exfiltration Over Alternative Protocol', 'TA0010', 'Adversaries may exfiltrate data using alternative protocols')
ON CONFLICT (technique_id) DO NOTHING;

-- Sub-techniques
INSERT INTO mitre_subtechniques (subtechnique_id, technique_id, subtechnique_name, description) VALUES
 ('T1595.001', 'T1595', 'Scanning IP Blocks', 'Adversaries may scan victim IP blocks to gather information'),
 ('T1595.002', 'T1595', 'Vulnerability Scanning', 'Adversaries may scan victim systems for known vulnerabilities'),
 ('T1566.001', 'T1566', 'Spearphishing Attachment', 'Adversaries may send spearphishing emails with malicious attachments'),
 ('T1566.002', 'T1566', 'Spearphishing Link', 'Adversaries may send spearphishing emails with malicious links'),
 ('T1021.001', 'T1021', 'Remote Desktop Protocol', 'Adversaries may use RDP to move through the environment'),
 ('T1021.004', 'T1021', 'SSH', 'Adversaries may use SSH to move through the environment'),
 ('T1071.001', 'T1071', 'Web Protocols', 'Adversaries may use web protocols for C2 communication'),
 ('T1071.004', 'T1071', 'DNS', 'Adversaries may abuse DNS for C2 communication'),
 ('T1041.001', 'T1041', 'Exfiltration Over C2 Channel', 'Adversaries may exfiltrate data over their C2 channel')
ON CONFLICT (subtechnique_id) DO NOTHING;

-- Sample Attack Pattern Rules
INSERT INTO attack_pattern_rules (rule_name, technique_id, condition, condition_description, severity, enabled) VALUES
 ('High Port Scan Score', 'T1595', '{"port_scan_score": {"$gt": 0.7}}', 'Port scan score above 0.7 indicates active scanning', 'medium', true),
 ('Sequential Port Access', 'T1595', '{"sequential_port_count": {"$gt": 20}}', 'More than 20 sequential port accesses', 'high', true),
 ('High Unique Dst IPs', 'T1590', '{"unique_dst_ips": {"$gt": 50}}', 'More than 50 unique destination IPs in a window', 'medium', true),
 ('New Internal Connections', 'T1021', '{"new_connections_per_sec": {"$gt": 10}}', 'More than 10 new connections per second internally', 'high', true),
 ('Beacon Pattern Detected', 'T1071', '{"beacon_score": {"$gt": 0.6}}', 'Regular beaconing intervals detected', 'critical', true),
 ('High Outbound Bytes', 'T1041', '{"outbound_bytes_ratio": {"$gt": 0.9}}', 'Outbound bytes exceed 90% of total traffic', 'high', true),
 ('Unusual Port Combinations', 'T1190', '{"unusual_port_combo_score": {"$gt": 0.5}}', 'Unusual port combinations for the protocol', 'medium', true),
 ('RST Flag Anomaly', 'T1595', '{"flag_rst_ratio": {"$gt": 0.3}}', 'RST flags exceed 30% of total flags', 'low', true)
ON CONFLICT (rule_id) DO NOTHING;

-- =============================================================================
-- Row Level Security (optional, for multi-tenant deployments)
-- =============================================================================
-- ALTER TABLE flow_records ENABLE ROW LEVEL SECURITY;
-- CREATE POLICY flow_records_policy ON flow_records USING (true);

-- =============================================================================
-- Continuous Aggregates for common queries
-- =============================================================================
CREATE MATERIALIZED VIEW IF NOT EXISTS flow_stats_hourly
WITH (timescaledb.continuous) AS
SELECT
 time_bucket('1 hour', timestamp) AS bucket,
 src_ip,
 dst_ip,
 COUNT(*) AS flow_count,
 SUM(total_fwd_bytes + total_bwd_bytes) AS total_bytes,
 SUM(total_fwd_packets + total_bwd_packets) AS total_packets,
 AVG(flow_duration) AS avg_duration
FROM flow_records
GROUP BY bucket, src_ip, dst_ip;

CREATE INDEX IF NOT EXISTS idx_flow_stats_hourly_bucket ON flow_stats_hourly(bucket DESC);

-- Refresh policy
SELECT add_continuous_aggregate_policy('flow_stats_hourly',
 start_offset => INTERVAL '3 hours',
 end_offset => INTERVAL '1 hour',
 schedule_interval => INTERVAL '1 hour');
