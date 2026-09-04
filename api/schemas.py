"""Pydantic schemas for NetSentinel AI API."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class FlowFeatures(BaseModel):
    """31 flow-level network features."""

    model_config = ConfigDict(from_attributes=True)

    timestamp: datetime
    time_window: int = 60
    src_ip: str
    dst_ip: str
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    protocol: Optional[int] = None
    flow_duration: Optional[float] = None
    total_fwd_packets: Optional[int] = None
    total_bwd_packets: Optional[int] = None
    total_fwd_bytes: Optional[int] = None
    total_bwd_bytes: Optional[int] = None
    flow_bytes_per_sec: Optional[float] = None
    flow_packets_per_sec: Optional[float] = None
    fwd_iat_mean: Optional[float] = None
    fwd_iat_std: Optional[float] = None
    fwd_iat_max: Optional[float] = None
    fwd_iat_min: Optional[float] = None
    bwd_iat_mean: Optional[float] = None
    bwd_iat_std: Optional[float] = None
    flag_syn_count: Optional[int] = None
    flag_ack_count: Optional[int] = None
    flag_fin_count: Optional[int] = None
    flag_rst_count: Optional[int] = None
    flag_psh_count: Optional[int] = None
    flag_urg_count: Optional[int] = None
    active_mean: Optional[float] = None
    idle_mean: Optional[float] = None
    fwd_avg_bytes_per_pkt: Optional[float] = None
    bwd_avg_bytes_per_pkt: Optional[float] = None
    label: Optional[str] = None
    dataset_source: Optional[str] = None


class PacketFeatures(BaseModel):
    """15 packet-level network features."""

    model_config = ConfigDict(from_attributes=True)

    ttl_mean: Optional[float] = None
    ttl_std: Optional[float] = None
    ttl_min: Optional[int] = None
    ttl_max: Optional[int] = None
    tcp_window_mean: Optional[float] = None
    tcp_window_std: Optional[float] = None
    fragment_count: int = 0
    fragment_flag_set: bool = False
    avg_payload_size: Optional[float] = None
    payload_size_std: Optional[float] = None
    payload_size_max: Optional[int] = None
    payload_entropy: Optional[float] = None
    retransmission_count: int = 0
    duplicate_ack_count: int = 0
    port_scan_score: float = 0.0


class StateVector(BaseModel):
    """32-dimensional state vector representing network state at a time window."""

    model_config = ConfigDict(from_attributes=True)

    n_active_flows: float
    n_new_flows: float
    n_closed_flows: float
    mean_flow_duration: float
    std_flow_duration: float
    mean_bytes_per_flow: float
    std_bytes_per_flow: float
    mean_packets_per_flow: float
    std_packets_per_flow: float
    total_bytes: float
    total_packets: float
    bytes_per_sec: float
    packets_per_sec: float
    syn_ratio: float
    ack_ratio: float
    fin_ratio: float
    rst_ratio: float
    psh_ratio: float
    port_scan_score: float
    syn_flood_score: float
    ack_flood_score: float
    retransmission_rate: float
    unique_src_ips: float
    unique_dst_ips: float
    new_connections_per_sec: float
    failed_connections_ratio: float
    mean_ttl: float
    std_ttl: float
    mean_tcp_window: float
    avg_payload_size: float
    payload_entropy_mean: float
    dst_port_entropy: float


class TopFeature(BaseModel):
    """Top contributing feature for explainability."""

    model_config = ConfigDict(from_attributes=True)

    feature: str
    shap_value: float


class MITRETechnique(BaseModel):
    """MITRE ATT&CK technique reference."""

    model_config = ConfigDict(from_attributes=True)

    technique_id: str
    technique_name: str
    tactic_id: str


class PredictionItem(BaseModel):
    """Single time-window prediction result."""

    model_config = ConfigDict(from_attributes=True)

    time_window: str
    infiltration_probability: float
    predicted_stage: str
    mitre_techniques: List[str] = Field(default_factory=list)
    top_features: List[TopFeature] = Field(default_factory=list)
    flagged_flows: List[Dict[str, Any]] = Field(default_factory=list)


class AnalysisRequest(BaseModel):
    """Request schema for analysis endpoint."""

    model_config = ConfigDict(from_attributes=True)

    filename: str
    file_type: str
    session_id: Optional[str] = None


class PredictionResponse(BaseModel):
    """Full prediction response for a completed session."""

    model_config = ConfigDict(from_attributes=True)

    session_id: str
    timestamp: datetime
    predictions: List[PredictionItem] = Field(default_factory=list)
    timeline: List[Dict[str, Any]] = Field(default_factory=list)


class SessionStatus(BaseModel):
    """Session processing status."""

    model_config = ConfigDict(from_attributes=True)

    session_id: str
    status: str
    progress: float = 0.0
    current_step: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standardized error response."""

    model_config = ConfigDict(from_attributes=True)

    error: str
    detail: str
    timestamp: datetime = Field(default_factory=_utc_now)


class DatasetInfo(BaseModel):
    """Built-in dataset metadata."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    records: Optional[int] = None
    attack_types: List[str] = Field(default_factory=list)
    source_url: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""

    model_config = ConfigDict(from_attributes=True)

    status: str
    timestamp: datetime = Field(default_factory=_utc_now)
    database: Optional[str] = None
    redis: Optional[str] = None
    model_loaded: Optional[bool] = None
    details: Dict[str, Any] = Field(default_factory=dict)
