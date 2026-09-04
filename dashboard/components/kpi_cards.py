"""KPI Cards component."""

import streamlit as st

from dashboard.config import (
	CRITICAL_RED,
	SAFE_GREEN,
	SURFACE,
	TEXT_MUTED,
	TEXT_SECONDARY,
	TEXT_PRIMARY,
	THREAT_ORANGE,
	WARNING_YELLOW,
)
from dashboard.utils.helpers import get_threat_color, get_threat_label


KPI_DEFS = [
    {"key": "threat_level", "label": "Threat Level", "icon": "🚨", "card_class": "kpi-threat"},
    {"key": "active_flows", "label": "Active Flows", "icon": "🌐", "card_class": "kpi-flows"},
    {"key": "attack_stage", "label": "Attack Stage", "icon": "🎯", "card_class": "kpi-stage"},
    {"key": "model_confidence", "label": "Model Confidence", "icon": "🧠", "card_class": "kpi-conf"},
    {"key": "data_processed", "label": "Data Processed", "icon": "📄", "card_class": "kpi-data"},
]


def _get_trend(label, threat_label):
    if label == "threat_level":
        if threat_label in ("CRITICAL", "THREAT"):
            return "up", "Rising"
        elif threat_label == "WARNING":
            return "neutral", "Stable"
        else:
            return "down", "Safe"
    elif label == "model_confidence":
        return "up", "High"
    elif label == "active_flows":
        return "neutral", "Normal"
    else:
        return "neutral", "Normal"


def render_kpi_cards(metrics: dict, threat_level: dict = None) -> None:
    """Render a row of 5 KPI cards.

    Args:
        metrics: Dict of metric key -> value (e.g. from results["metrics"]).
        threat_level: Optional dict with keys "label" and "probability".
    """
    if threat_level is None:
        threat_level = {}

    st.markdown('<div class="kpi-grid">', unsafe_allow_html=True)
    cols = st.columns(5)

    threat_label = str(threat_level.get("label", "SAFE")).upper()

    for i, kpi in enumerate(KPI_DEFS):
        with cols[i]:
            key = kpi["key"]
            card_class = kpi["card_class"]

            if key == "threat_level":
                value = threat_label
                formatter = str
            else:
                raw = metrics.get(key, "—")
                formatter = str
                if isinstance(raw, dict):
                    value = raw.get("value", "—")
                else:
                    value = raw

            display_value = formatter(value) if value != "—" else "—"
            direction, trend_text = _get_trend(kpi["label"], threat_label)

            # Threat level card gets color-coded value
            if key == "threat_level":
                prob = threat_level.get("probability", 0.0)
                threat_color = get_threat_color(prob)
                value_html = f'<span style="color:{threat_color};">{display_value}</span>'
            else:
                value_html = display_value

            st.markdown(
                f'<div class="kpi-card {card_class}">'
                f'<div class="kpi-icon">{kpi["icon"]}</div>'
                f'<div class="kpi-label">{kpi["label"]}</div>'
                f'<div class="kpi-value">{value_html}</div>'
                f'<div class="kpi-trend {direction}">{trend_text}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)
