"""SQLAlchemy ORM models for NetSentinel AI.

Mirrors db/init.sql (§2 flow_records, §3 packet_features, §5 predictions,
§6 sessions, §8 MITRE reference, §9 ml_models / ml_predictions / alerts).

NOTE on predictions naming:
- ``predictions`` (§5) stores per-session time-window infiltration results
  (UUID PK, FK from sessions). Used by the analysis API.
- ``ml_predictions`` (§9) stores per-model registry-linked anomaly
  classifications (BIGSERIAL PK, FK to ml_models). ``alerts`` in init.sql
  references ``ml_predictions``; the legacy ORM ``Alert`` below still points
  at ``predictions`` for API backwards-compat (see gap note in alembic
  migration). Keep both table names distinct — do NOT rename either.

Timezone columns use generic ``DateTime(timezone=True)`` (compiles to
TIMESTAMPTZ on PostgreSQL, works on SQLite) instead of the removed
``postgresql.TIMESTAMPTZ`` (SQLAlchemy 2.x).
"""

import uuid

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from configs.database import Base


class Session(Base):
    """Analysis session tracking a single uploaded file."""

    __tablename__ = "sessions"

    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    filename = Column(String(255), nullable=True)
    file_size_bytes = Column(BigInteger, nullable=True)
    total_flows = Column(Integer, nullable=True)
    model_version = Column(String(50), nullable=True)
    status = Column(String(20), nullable=False, server_default="processing")

    # Relationships
    predictions = relationship(
        "Prediction", back_populates="session", cascade="all, delete-orphan"
    )


class Prediction(Base):
    """Individual prediction result for a time window."""

    __tablename__ = "predictions"

    prediction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sessions.session_id", ondelete="CASCADE"),
        nullable=False,
    )
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    time_window_start = Column(DateTime(timezone=True), nullable=False)
    time_window_end = Column(DateTime(timezone=True), nullable=False)
    infiltration_prob = Column(Float, nullable=False)
    predicted_stage = Column(String(50), nullable=False)
    mitre_techniques = Column(ARRAY(String), nullable=True, server_default=text("'{}'"))
    top_features = Column(JSON, nullable=True, server_default=text("'{}'::jsonb"))
    explanation = Column(JSON, nullable=True, server_default=text("'{}'::jsonb"))

    # Relationships
    session = relationship("Session", back_populates="predictions")
    alerts = relationship("Alert", back_populates="prediction", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_predictions_session", "session_id"),
        Index("idx_predictions_timestamp", "timestamp"),
    )


class FlowRecord(Base):
    """Individual flow record extracted from network traffic."""

    __tablename__ = "flow_records"

    flow_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    time_window = Column(Integer, nullable=False, server_default="60")

    # Flow identification
    src_ip = Column(INET, nullable=False)
    dst_ip = Column(INET, nullable=False)
    src_port = Column(Integer, nullable=True)
    dst_port = Column(Integer, nullable=True)
    protocol = Column(Integer, nullable=True)

    # Flow metrics
    flow_duration = Column(Float, nullable=True)
    total_fwd_packets = Column(Integer, nullable=True)
    total_bwd_packets = Column(Integer, nullable=True)
    total_fwd_bytes = Column(BigInteger, nullable=True)
    total_bwd_bytes = Column(BigInteger, nullable=True)
    flow_bytes_per_sec = Column(Float, nullable=True)
    flow_packets_per_sec = Column(Float, nullable=True)

    # Inter-arrival time statistics
    fwd_iat_mean = Column(Float, nullable=True)
    fwd_iat_std = Column(Float, nullable=True)
    fwd_iat_max = Column(Float, nullable=True)
    fwd_iat_min = Column(Float, nullable=True)
    bwd_iat_mean = Column(Float, nullable=True)
    bwd_iat_std = Column(Float, nullable=True)

    # TCP flags (bitmask distribution)
    flag_syn_count = Column(Integer, nullable=True)
    flag_ack_count = Column(Integer, nullable=True)
    flag_fin_count = Column(Integer, nullable=True)
    flag_rst_count = Column(Integer, nullable=True)
    flag_psh_count = Column(Integer, nullable=True)
    flag_urg_count = Column(Integer, nullable=True)

    # Derived features
    active_mean = Column(Float, nullable=True)
    idle_mean = Column(Float, nullable=True)
    fwd_avg_bytes_per_pkt = Column(Float, nullable=True)
    bwd_avg_bytes_per_pkt = Column(Float, nullable=True)

    # Label
    label = Column(String(50), nullable=True)
    dataset_source = Column(String(100), nullable=True)

    __table_args__ = (
        Index("idx_flow_records_timestamp", "timestamp"),
        Index("idx_flow_records_src_dst", "src_ip", "dst_ip"),
        Index("idx_flow_records_dataset", "dataset_source"),
    )


class PacketFeatures(Base):
    """Packet-level features for one flow (init.sql §3, plain table).

    Plain table (no timestamp column) — NOT a TimescaleDB hypertable.
    Mirrors ``packet_features``: UUID PK ``packet_group_id``, FK ``flow_id``
    → ``flow_records.flow_id`` ON DELETE CASCADE, plus 15 feature columns.
    """

    __tablename__ = "packet_features"

    packet_group_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flow_id = Column(
        UUID(as_uuid=True),
        ForeignKey("flow_records.flow_id", ondelete="CASCADE"),
        nullable=True,
    )

    # TTL analysis
    ttl_mean = Column(Float, nullable=True)
    ttl_std = Column(Float, nullable=True)
    ttl_min = Column(Integer, nullable=True)
    ttl_max = Column(Integer, nullable=True)

    # TCP window analysis
    tcp_window_mean = Column(Float, nullable=True)
    tcp_window_std = Column(Float, nullable=True)

    # Fragmentation
    fragment_count = Column(Integer, nullable=True, server_default=text("0"))
    fragment_flag_set = Column(Boolean, nullable=True, server_default=text("false"))

    # Payload analysis
    avg_payload_size = Column(Float, nullable=True)
    payload_size_std = Column(Float, nullable=True)
    payload_size_max = Column(Integer, nullable=True)
    payload_entropy = Column(Float, nullable=True)

    # Behavioral features
    retransmission_count = Column(Integer, nullable=True, server_default=text("0"))
    duplicate_ack_count = Column(Integer, nullable=True, server_default=text("0"))
    port_scan_score = Column(Float, nullable=True, server_default=text("0.0"))

    # Relationship (no back_populates on FlowRecord to keep it byte-equivalent)
    flow = relationship("FlowRecord")

    __table_args__ = (Index("idx_packet_features_flow_id", "flow_id"),)


class Alert(Base):
    """Security alert generated from a prediction."""

    __tablename__ = "alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    prediction_id = Column(
        UUID(as_uuid=True),
        ForeignKey("predictions.prediction_id", ondelete="CASCADE"),
        nullable=False,
    )
    severity = Column(String(20), nullable=False, server_default="medium")
    alert_type = Column(String(50), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    src_ip = Column(INET, nullable=True)
    dst_ip = Column(INET, nullable=True)
    dst_port = Column(Integer, nullable=True)
    technique_id = Column(String(50), nullable=True)
    mitre_tactic = Column(String(100), nullable=True)
    kill_chain_phase = Column(String(100), nullable=True)
    status = Column(String(20), nullable=False, server_default="open")
    assigned_to = Column(String(255), nullable=True)
    resolution_notes = Column(String, nullable=True)
    first_seen = Column(DateTime(timezone=True), nullable=False)
    last_seen = Column(DateTime(timezone=True), nullable=False)
    alert_count = Column(Integer, nullable=False, server_default="1")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, onupdate=func.now()
    )
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    prediction = relationship("Prediction", back_populates="alerts")

    __table_args__ = (
        Index("idx_alerts_status_severity", "status", "severity"),
        Index("idx_alerts_ts", "first_seen"),
        Index("idx_alerts_technique", "technique_id"),
    )


class MLModel(Base):
    """ML model registry entry."""

    __tablename__ = "ml_models"

    model_id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=False)
    model_type = Column(String(50), nullable=False)
    framework = Column(String(50), nullable=True)
    artifact_path = Column(String(500), nullable=False)
    artifact_sha256 = Column(String(64), nullable=True)
    training_data_start = Column(DateTime(timezone=True), nullable=True)
    training_data_end = Column(DateTime(timezone=True), nullable=True)
    training_samples = Column(BigInteger, nullable=True)
    features_used = Column(JSON, nullable=True, server_default=text("'{}'::jsonb"))
    hyperparameters = Column(JSON, nullable=True, server_default=text("'{}'::jsonb"))
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    auc_roc = Column(Float, nullable=True)
    status = Column(String(20), nullable=False, server_default="training")
    promoted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("model_name", "model_version", name="uq_ml_models_name_version"),
        Index("idx_ml_models_name_version", "model_name", "model_version"),
        Index("idx_ml_models_status", "status"),
    )


class MitreTactic(Base):
    """MITRE ATT&CK tactic (init.sql §8, ``mitre_tactics``)."""

    __tablename__ = "mitre_tactics"

    tactic_id = Column(Text, primary_key=True)
    tactic_name = Column(Text, nullable=False)
    tactic_ref = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    techniques = relationship(
        "MitreTechnique", back_populates="tactic", cascade="all, delete-orphan"
    )


# Backwards-compatible alias (task allows MitreTactic/Tactic naming).
Tactic = MitreTactic


class MitreTechnique(Base):
    """MITRE ATT&CK technique (init.sql §8, ``mitre_techniques``)."""

    __tablename__ = "mitre_techniques"

    technique_id = Column(Text, primary_key=True)
    technique_name = Column(Text, nullable=False)
    tactic_id = Column(Text, ForeignKey("mitre_tactics.tactic_id"), nullable=True)
    description = Column(Text, nullable=True)
    detection_guidance = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    tactic = relationship("MitreTactic", back_populates="techniques")
    subtechniques = relationship(
        "MitreSubtechnique", back_populates="technique", cascade="all, delete-orphan"
    )
    rules = relationship(
        "AttackPatternRule", back_populates="technique", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("idx_mitre_techniques_tactic", "tactic_id"),)


class MitreSubtechnique(Base):
    """MITRE ATT&CK sub-technique (init.sql §8, ``mitre_subtechniques``)."""

    __tablename__ = "mitre_subtechniques"

    subtechnique_id = Column(Text, primary_key=True)
    technique_id = Column(
        Text, ForeignKey("mitre_techniques.technique_id"), nullable=True
    )
    subtechnique_name = Column(Text, nullable=False)
    description = Column(Text, nullable=True)

    technique = relationship("MitreTechnique", back_populates="subtechniques")

    __table_args__ = (Index("idx_mitre_subtechniques_technique", "technique_id"),)


class AttackPatternRule(Base):
    """Detectable attack-pattern rule (init.sql §8, ``attack_pattern_rules``)."""

    __tablename__ = "attack_pattern_rules"

    rule_id = Column(Integer, primary_key=True, autoincrement=True)
    rule_name = Column(Text, nullable=False)
    technique_id = Column(
        Text, ForeignKey("mitre_techniques.technique_id"), nullable=True
    )
    condition = Column(JSONB, nullable=False)
    condition_description = Column(Text, nullable=True)
    severity = Column(Text, nullable=True)
    enabled = Column(Boolean, nullable=True, server_default=text("true"))
    created_by = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    technique = relationship("MitreTechnique", back_populates="rules")

    __table_args__ = (
        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="ck_attack_pattern_rule_severity",
        ),
        Index(
            "idx_attack_patterns_technique",
            "technique_id",
            postgresql_where=text("enabled = true"),
        ),
    )


class MlPrediction(Base):
    """Registry-linked anomaly classification (init.sql §9, ``ml_predictions``).

    BIGSERIAL PK ``prediction_id``; FK ``model_id`` → ``ml_models``.
    Distinct from §5 ``predictions`` (UUID PK, per-session time windows).
    """

    __tablename__ = "ml_predictions"

    prediction_id = Column(BigInteger, primary_key=True, autoincrement=True)
    model_id = Column(Integer, ForeignKey("ml_models.model_id"), nullable=True)
    session_id = Column(UUID(as_uuid=True), nullable=True)
    predicted_class = Column(Text, nullable=True)
    anomaly_score = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    attack_type = Column(Text, nullable=True)
    technique_id = Column(Text, nullable=True)
    subtechnique_id = Column(Text, nullable=True)
    src_ip = Column(INET, nullable=True)
    dst_ip = Column(INET, nullable=True)
    dst_port = Column(Integer, nullable=True)
    ts = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    model = relationship("MLModel")

    __table_args__ = (
        Index("idx_ml_predictions_ts", "ts", "anomaly_score"),
        Index(
            "idx_ml_predictions_anomalies",
            "ts",
            postgresql_where=text("predicted_class != 'normal'"),
        ),
    )
