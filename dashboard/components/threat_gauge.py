"""Threat level gauge component."""

import plotly.graph_objects as go
import streamlit as st


def render_threat_gauge(level: str, probability: float):
    """Render a circular threat gauge with pulsing animation for critical levels."""
    colors = {
        "LOW": "#22c55e",
        "MEDIUM": "#eab308",
        "HIGH": "#f97316",
        "CRITICAL": "#ef4444",
        "WARNING": "#eab308",
        "SAFE": "#22c55e",
        "THREAT": "#f97316",
    }

    color = colors.get(level.upper(), "#94a3b8")
    pulse_class = "pulse-critical" if level.upper() in ("CRITICAL", "HIGH") else ""

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(probability * 100, 1),
        title={"text": f"Threat Level: {level}", "font": {"size": 18, "color": "#e2e8f0"}},
        number={"suffix": "%", "font": {"size": 36, "color": color}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#1e2a3a", "tickfont": {"color": "#94a3b8", "size": 10}},
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "#131a2b",
            "borderwidth": 2,
            "bordercolor": "#1e2a3a",
            "steps": [
                {"range": [0, 30], "color": "rgba(34,197,94,0.12)"},
                {"range": [30, 50], "color": "rgba(234,179,8,0.12)"},
                {"range": [50, 70], "color": "rgba(249,115,22,0.12)"},
                {"range": [70, 100], "color": "rgba(239,68,68,0.12)"},
            ],
        },
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#e2e8f0"},
        height=300,
        margin={"l": 30, "r": 30, "t": 50, "b": 30},
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # CSS label badge
    st.markdown(
        f'<div class="threat-gauge-label {pulse_class}" style="text-align:center;">'
        f'{level} - {probability*100:.1f}%</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    render_threat_gauge("HIGH", 0.87)
