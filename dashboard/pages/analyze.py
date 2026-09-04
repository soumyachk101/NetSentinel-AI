"""
Analysis page for traffic upload and processing.
SOC Command Center main dashboard.
"""

import time
from datetime import datetime

import plotly.graph_objects as go
import streamlit as st

from dashboard.components.flagged_flows import render_flagged_flows
from dashboard.components.feature_importance import render_feature_importance
from dashboard.components.kpi_cards import render_kpi_cards
from dashboard.components.mitre_timeline import render_mitre_timeline
from dashboard.components.probability_chart import render_probability_timeline
from dashboard.components.threat_gauge import render_threat_gauge
from dashboard.components.topology_map import render_network_topology
from dashboard.components.upload_zone import render_upload_zone
from dashboard.config import (
	BACKGROUND,
	CRITICAL_RED,
	SAFE_GREEN,
	SURFACE,
	THREAT_ORANGE,
	TEXT_PRIMARY,
	TEXT_SECONDARY,
	TEXT_MUTED,
	WARNING_YELLOW,
)
from dashboard.styles import inject_css
from dashboard.utils.helpers import generate_full_mock_results

inject_css()


def render() -> None:
    """Render the main analysis dashboard."""
    st.markdown('<div class="page-container">', unsafe_allow_html=True)

    _render_header()
    _render_upload_section()

    results = st.session_state.get("analysis_results")
    if results:
        _render_dashboard(results)
    elif st.session_state.get("demo_mode", True):
        if st.button("🚀 Load Demo Data", type="primary", use_container_width=True):
            with st.spinner("Running AI analysis pipeline..."):
                _run_analysis()
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


def _render_header() -> None:
    """Render page header with SOC-style branding."""
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown(
            """
            <div class="section-header">
                <h2 class="section-title">Attack Forecasting Dashboard</h2>
                <p class="section-subtitle">Real-time intrusion prediction powered by deep learning</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        if st.session_state.get("analysis_results"):
            st.markdown(
                """
                <div class="live-indicator">
                    <span class="live-dot"></span>
                    <span>LIVE</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_upload_section() -> None:
    """Render upload area when no results exist."""
    if st.session_state.get("analysis_results") is None:
        render_upload_zone()


def _render_dashboard(results: dict) -> None:
    """Render full dashboard with all panels."""
    _render_kpi_row(results)
    _render_main_panels(results)
    _render_bottom_panels(results)


def _run_analysis() -> None:
    """Simulate analysis with progress."""
    progress_bar = st.progress(0, text="Initializing models...")
    steps = [
        ("Extracting flow features...", 0.2),
        ("Running inference pipeline...", 0.5),
        ("Computing SHAP explanations...", 0.7),
        ("Generating MITRE predictions...", 0.85),
        ("Finalizing report...", 1.0),
    ]
    for text, pct in steps:
        progress_bar.progress(pct, text=text)
        time.sleep(0.7)
    progress_bar.empty()

    st.session_state["analysis_results"] = generate_full_mock_results()
    st.session_state["current_session"] = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S"),
        "timestamp": datetime.now().isoformat(),
        "source": "demo" if st.session_state.get("demo_mode") else "upload",
        "label": f"Session {datetime.now().strftime('%H:%M:%S')}",
    }


def _render_kpi_row(results: dict) -> None:
    """Render KPI metric cards."""
    st.markdown('<div class="kpi-grid">', unsafe_allow_html=True)
    render_kpi_cards(results.get("metrics", {}), threat_level=results.get("threat_level", {}))
    st.markdown('</div>', unsafe_allow_html=True)


def _render_main_panels(results: dict) -> None:
    """Render the two-column main area: threat gauge + probability timeline."""
    col_gauge, col_prob = st.columns(2)
    with col_gauge:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title"><span class="title-icon">🚨</span> Threat Assessment</div>', unsafe_allow_html=True)
        threat_level = results.get("threat_level", {})
        render_threat_gauge(
            level=threat_level.get("label", "SAFE"),
            probability=threat_level.get("probability", 0.0),
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_prob:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title"><span class="title-icon">📊</span> Infiltration Probability</div>', unsafe_allow_html=True)
        timeline = results.get("predictions", {}).get("timeline", [])
        render_probability_timeline(timeline)
        st.markdown('</div>', unsafe_allow_html=True)


def _render_bottom_panels(results: dict) -> None:
    """Render bottom row: MITRE timeline + topology, then feature importance + flagged flows."""
    col_top, col_topo = st.columns(2)
    with col_top:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        predictions = results.get("predictions", {})
        render_mitre_timeline(
            predictions=predictions.get("timeline", []),
            current_stage=predictions.get("current_stage", "Normal"),
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_topo:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title"><span class="title-icon">🌐</span> Network Topology</div>', unsafe_allow_html=True)
        topology = results.get("topology", {})
        render_network_topology(
            nodes=topology.get("nodes", []),
            edges=topology.get("edges", []),
        )
        st.markdown('</div>', unsafe_allow_html=True)

    col_imp, col_flows = st.columns(2)
    with col_imp:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title"><span class="title-icon">🧠</span> Feature Importance (SHAP)</div>', unsafe_allow_html=True)
        shap_values = results.get("shap_values", {})
        render_feature_importance(shap_values)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_flows:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title"><span class="title-icon">⚠️</span> Flagged Flows</div>', unsafe_allow_html=True)
        flagged = results.get("flagged_flows", [])
        render_flagged_flows(flagged)
        st.markdown('</div>', unsafe_allow_html=True)
