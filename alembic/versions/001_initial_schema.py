"""Initial schema migration

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-09-03

Creates all tables matching docs/06-schema.md:
- flow_records (time-series, TimescaleDB hypertable)
- packet_features (plain table — no timestamp col, NOT a hypertable)
- predictions
- sessions
- mitre_tactics
- mitre_techniques
- mitre_subtechniques
- attack_pattern_rules
- ml_models
- ml_predictions
- alerts
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all tables."""
    # ---- Extensions ----
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb;")
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    # ---- MITRE ATT&CK Reference Tables ----
    op.create_table(
    "mitre_tactics",
    sa.Column("tactic_id", sa.String(length=10), primary_key=True),
    sa.Column("tactic_name", sa.String(length=100), nullable=False),
    sa.Column("tactic_ref", sa.String(length=255)),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
    "mitre_techniques",
    sa.Column("technique_id", sa.String(length=20), primary_key=True),
    sa.Column("technique_name", sa.String(length=255), nullable=False),
    sa.Column("tactic_id", sa.String(length=10), sa.ForeignKey("mitre_tactics.tactic_id")),
    sa.Column("description", sa.Text()),
    sa.Column("detection_guidance", sa.Text()),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_mitre_techniques_tactic", "mitre_techniques", ["tactic_id"])

    op.create_table(
    "mitre_subtechniques",
    sa.Column("subtechnique_id", sa.String(length=30), primary_key=True),
    sa.Column("technique_id", sa.String(length=20), sa.ForeignKey("mitre_techniques.technique_id")),
    sa.Column("subtechnique_name", sa.String(length=255), nullable=False),
    sa.Column("description", sa.Text()),
    )
    op.create_index("idx_mitre_subtechniques_technique", "mitre_subtechniques", ["technique_id"])

    op.create_table(
    "attack_pattern_rules",
    sa.Column("rule_id", sa.Integer, primary_key=True, autoincrement=True),
    sa.Column("rule_name", sa.String(length=255), nullable=False),
    sa.Column("technique_id", sa.String(length=20), sa.ForeignKey("mitre_techniques.technique_id")),
    sa.Column("condition", postgresql.JSONB, nullable=False),
    sa.Column("condition_description", sa.Text()),
    sa.Column("severity", sa.String(length=10), nullable=False),
    sa.CheckConstraint("severity IN ('low', 'medium', 'high', 'critical')", name="ck_rule_severity"),
    sa.Column("enabled", sa.Boolean, server_default=sa.text("true")),
    sa.Column("created_by", sa.String(length=100)),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index(
    "idx_attack_patterns_technique",
    "attack_pattern_rules",
    ["technique_id"],
    postgresql_where=sa.text("enabled = true"),
    )

    # ---- Sessions ----
    op.create_table(
    "sessions",
    sa.Column("session_id", postgresql.UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    sa.Column("filename", sa.String(length=255)),
    sa.Column("file_size_bytes", sa.BigInteger),
    sa.Column("total_flows", sa.Integer),
    sa.Column("model_version", sa.String(length=50)),
    sa.Column("status", sa.String(length=20)),
    )
    op.create_index("idx_sessions_created_at", "sessions", ["created_at"], postgresql_using=None, unique=False)
    op.create_index("idx_sessions_status", "sessions", ["status"])

    # ---- Flow Records (TimescaleDB Hypertable) ----
    flow_records = op.create_table(
    "flow_records",
    sa.Column("flow_id", postgresql.UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
    sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    sa.Column("time_window", sa.Integer, server_default=sa.text("60")),
    sa.Column("src_ip", postgresql.INET, nullable=False),
    sa.Column("dst_ip", postgresql.INET, nullable=False),
    sa.Column("src_port", sa.Integer),
    sa.Column("dst_port", sa.Integer),
    sa.Column("protocol", sa.Integer),
    sa.Column("flow_duration", sa.Float),
    sa.Column("total_fwd_packets", sa.Integer),
    sa.Column("total_bwd_packets", sa.Integer),
    sa.Column("total_fwd_bytes", sa.BigInteger),
    sa.Column("total_bwd_bytes", sa.BigInteger),
    sa.Column("flow_bytes_per_sec", sa.Float),
    sa.Column("flow_packets_per_sec", sa.Float),
    sa.Column("fwd_iat_mean", sa.Float),
    sa.Column("fwd_iat_std", sa.Float),
    sa.Column("fwd_iat_max", sa.Float),
    sa.Column("fwd_iat_min", sa.Float),
    sa.Column("bwd_iat_mean", sa.Float),
    sa.Column("bwd_iat_std", sa.Float),
    sa.Column("flag_syn_count", sa.Integer),
    sa.Column("flag_ack_count", sa.Integer),
    sa.Column("flag_fin_count", sa.Integer),
    sa.Column("flag_rst_count", sa.Integer),
    sa.Column("flag_psh_count", sa.Integer),
    sa.Column("flag_urg_count", sa.Integer),
    sa.Column("active_mean", sa.Float),
    sa.Column("idle_mean", sa.Float),
    sa.Column("fwd_avg_bytes_per_pkt", sa.Float),
    sa.Column("bwd_avg_bytes_per_pkt", sa.Float),
    sa.Column("label", sa.String(length=50)),
    sa.Column("dataset_source", sa.String(length=100)),
    )
    op.create_index("idx_flow_records_timestamp", "flow_records", ["timestamp"], postgresql_using=None, unique=False)
    op.create_index("idx_flow_records_src_ip", "flow_records", ["src_ip"])
    op.create_index("idx_flow_records_dst_ip", "flow_records", ["dst_ip"])
    op.create_index("idx_flow_records_label", "flow_records", ["label"])

    # Convert to hypertable
    op.execute("SELECT create_hypertable('flow_records', 'timestamp', if_not_exists => TRUE);")

    # ---- Packet Features (TimescaleDB Hypertable) ----
    op.create_table(
    "packet_features",
    sa.Column("packet_group_id", postgresql.UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
    sa.Column("flow_id", postgresql.UUID, sa.ForeignKey("flow_records.flow_id", ondelete="CASCADE")),
    sa.Column("ttl_mean", sa.Float),
    sa.Column("ttl_std", sa.Float),
    sa.Column("ttl_min", sa.Integer),
    sa.Column("ttl_max", sa.Integer),
    sa.Column("tcp_window_mean", sa.Float),
    sa.Column("tcp_window_std", sa.Float),
    sa.Column("fragment_count", sa.Integer, server_default=sa.text("0")),
    sa.Column("fragment_flag_set", sa.Boolean, server_default=sa.text("false")),
    sa.Column("avg_payload_size", sa.Float),
    sa.Column("payload_size_std", sa.Float),
    sa.Column("payload_size_max", sa.Integer),
    sa.Column("payload_entropy", sa.Float),
    sa.Column("retransmission_count", sa.Integer, server_default=sa.text("0")),
    sa.Column("duplicate_ack_count", sa.Integer, server_default=sa.text("0")),
    sa.Column("port_scan_score", sa.Float, server_default=sa.text("0.0")),
    )
    # packet_features is plain table (no time col) — NOT a hypertable.
    # NOTE: create_hypertable requires a timestamp column; packet_features has none,
    # so no hypertable conversion here (plain table + index only).
    op.create_index("idx_packet_features_flow_id", "packet_features", ["flow_id"])

    # ---- ML Model Registry ----
    op.create_table(
    "ml_models",
    sa.Column("model_id", sa.Integer, primary_key=True, autoincrement=True),
    sa.Column("model_name", sa.String(length=255), nullable=False),
    sa.Column("model_version", sa.String(length=50), nullable=False),
    sa.Column("model_type", sa.String(length=50), nullable=False),
    sa.Column("framework", sa.String(length=50)),
    sa.Column("artifact_path", sa.String(length=512), nullable=False),
    sa.Column("artifact_sha256", sa.String(length=64)),
    sa.Column("training_data_start", sa.DateTime(timezone=True)),
    sa.Column("training_data_end", sa.DateTime(timezone=True)),
    sa.Column("training_samples", sa.BigInteger),
    sa.Column("features_used", postgresql.JSONB),
    sa.Column("hyperparameters", postgresql.JSONB),
    sa.Column("precision", sa.Float),
    sa.Column("recall", sa.Float),
    sa.Column("f1_score", sa.Float),
    sa.Column("auc_roc", sa.Float),
    sa.Column(
    "status",
    sa.String(length=20),
    server_default=sa.text("'training'"),
    ),
    sa.CheckConstraint(
    "status IN ('training', 'staging', 'production', 'archived')",
    name="ck_model_status",
    ),
    sa.Column("promoted_at", sa.DateTime(timezone=True)),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_unique_constraint("uq_ml_models_name_version", "ml_models", ["model_name", "model_version"])

    # ---- ML Predictions ----
    op.create_table(
    "ml_predictions",
    sa.Column("prediction_id", sa.BigInteger, primary_key=True, autoincrement=True),
    sa.Column("model_id", sa.Integer, sa.ForeignKey("ml_models.model_id")),
    sa.Column("session_id", postgresql.UUID),
    sa.Column("predicted_class", sa.String(length=50)),
    sa.Column("anomaly_score", sa.Float),
    sa.Column("confidence", sa.Float),
    sa.Column("attack_type", sa.String(length=50)),
    sa.Column("technique_id", sa.String(length=20)),
    sa.Column("subtechnique_id", sa.String(length=30)),
    sa.Column("src_ip", postgresql.INET),
    sa.Column("dst_ip", postgresql.INET),
    sa.Column("dst_port", sa.Integer),
    sa.Column("ts", sa.DateTime(timezone=True)),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("idx_ml_predictions_ts", "ml_predictions", [sa.text("ts DESC"), sa.text("anomaly_score DESC")])
    op.create_index(
    "idx_ml_predictions_anomalies",
    "ml_predictions",
    ["ts"],
    postgresql_where=sa.text("predicted_class != 'normal'"),
    )

    # ---- Alerts ----
    op.create_table(
    "alerts",
    sa.Column("alert_id", sa.BigInteger, primary_key=True, autoincrement=True),
    sa.Column("prediction_id", sa.BigInteger, sa.ForeignKey("ml_predictions.prediction_id")),
    sa.Column("severity", sa.String(length=10), server_default=sa.text("'medium'")),
    sa.Column("alert_type", sa.String(length=50)),
    sa.Column("title", sa.String(length=255), nullable=False),
    sa.Column("description", sa.Text()),
    sa.Column("src_ip", postgresql.INET),
    sa.Column("dst_ip", postgresql.INET),
    sa.Column("dst_port", sa.Integer),
    sa.Column("technique_id", sa.String(length=20)),
    sa.Column("mitre_tactic", sa.String(length=100)),
    sa.Column("kill_chain_phase", sa.String(length=100)),
    sa.Column("status", sa.String(length=20), server_default=sa.text("'open'")),
    sa.CheckConstraint(
    "status IN ('open', 'investigating', 'resolved', 'false_positive')",
    name="ck_alert_status",
    ),
    sa.CheckConstraint(
    "severity IN ('low', 'medium', 'high', 'critical')",
    name="ck_alert_severity",
    ),
    sa.Column("assigned_to", sa.String(length=100)),
    sa.Column("resolution_notes", sa.Text()),
    sa.Column("first_seen", sa.DateTime(timezone=True), nullable=False),
    sa.Column("last_seen", sa.DateTime(timezone=True), nullable=False),
    sa.Column("alert_count", sa.Integer, server_default=sa.text("1")),
    sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    sa.Column("resolved_at", sa.DateTime(timezone=True)),
    )
    op.create_index(
    "idx_alerts_status_severity",
    "alerts",
    ["status", "severity"],
    postgresql_where=sa.text("status != 'resolved'"),
    )
    op.create_index("idx_alerts_ts", "alerts", [sa.text("first_seen DESC")])

    # ---- Predictions (from 06-schema.md section 5) ----
    op.create_table(
    "predictions",
    sa.Column("prediction_id", postgresql.UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
    sa.Column("session_id", postgresql.UUID, nullable=False),
    sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    sa.Column("time_window_start", sa.DateTime(timezone=True), nullable=False),
    sa.Column("time_window_end", sa.DateTime(timezone=True), nullable=False),
    sa.Column("infiltration_prob", sa.Float, nullable=False),
    sa.Column("predicted_stage", sa.String(length=50), nullable=False),
    sa.Column("mitre_techniques", postgresql.ARRAY(sa.String(length=20))),
    sa.Column("top_features", postgresql.JSONB),
    sa.Column("explanation", postgresql.JSONB),
    )
    op.create_index("idx_predictions_session", "predictions", ["session_id"])
    op.create_index("idx_predictions_timestamp", "predictions", ["timestamp"], postgresql_using=None, unique=False)

    # ---- Continuous Aggregate ----
    op.execute("""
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
    """)

    op.execute("CREATE INDEX IF NOT EXISTS idx_flow_stats_hourly_bucket ON flow_stats_hourly(bucket DESC);")
    op.execute("""
    SELECT add_continuous_aggregate_policy('flow_stats_hourly',
    start_offset => INTERVAL '3 hours',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');
    """)


def downgrade() -> None:
    """Drop all tables."""
    op.drop_table("flow_stats_hourly")
    op.drop_table("predictions")
    op.drop_table("alerts")
    op.drop_table("ml_predictions")
    op.drop_table("ml_models")
    op.drop_table("packet_features")
    op.drop_table("flow_records")
    op.drop_table("sessions")
    op.drop_table("attack_pattern_rules")
    op.drop_table("mitre_subtechniques")
    op.drop_table("mitre_techniques")
    op.drop_table("mitre_tactics")
