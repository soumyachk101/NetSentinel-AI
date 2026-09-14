"""Infiltration Probability Timeline component."""

import plotly.graph_objects as go
import streamlit as st

from dashboard.config import (
    BACKGROUND,
    CHART_COLORS,
    CRITICAL_RED,
    SAFE_GREEN,
    SURFACE,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    THREAT_ORANGE,
    WARNING_YELLOW,
    THREAT_THRESHOLDS,
)


def render_probability_timeline(timeline: list) -> None:
	"""Render infiltration probability timeline chart."""
	if not timeline:
		st.info("No prediction timeline data available.")
		return
	timestamps = [entry.get("timestamp", "") for entry in timeline]
	probs = [entry.get("infiltration_probability", 0.0) * 100 for entry in timeline]
	confidences = [entry.get("confidence", 0.0) * 100 for entry in timeline]
	fig = go.Figure()
	fig.add_hrect(y0=0, y1=30, line_width=0, fillcolor="rgba(34,197,94,0.06)", layer="below")
	fig.add_hrect(y0=30, y1=50, line_width=0, fillcolor="rgba(234,179,8,0.06)", layer="below")
	fig.add_hrect(y0=50, y1=70, line_width=0, fillcolor="rgba(249,115,22,0.06)", layer="below")
	fig.add_hrect(y0=70, y1=100, line_width=0, fillcolor="rgba(239,68,68,0.08)", layer="below")
	fig.add_trace(go.Scatter(x=timestamps, y=probs, mode="lines+markers", name="Infiltration Probability", line={"color": "#3b82f6", "width": 2.5, "shape": "spline"}, marker={"size": 4, "color": "#3b82f6"}, fill="tozeroy", fillcolor="rgba(59,130,246,0.08)"))
	fig.add_trace(go.Scatter(x=timestamps, y=[min(p + c, 100) for p, c in zip(probs, confidences)], mode="lines", name="Upper Confidence", line={"width": 0}, showlegend=False, hoverinfo="skip"))
	fig.add_trace(go.Scatter(x=timestamps, y=[max(p - c, 0) for p, c in zip(probs, confidences)], mode="lines", name="Lower Confidence", line={"width": 0}, fill="tonexty", fillcolor="rgba(59,130,246,0.05)", showlegend=False, hoverinfo="skip"))
	fig.add_hline(y=30, line_dash="dash", line_color="#22c55e", line_width=1, opacity=0.5, annotation_text="Safe", annotation_position="right", annotation={"font": {"size": 9, "color": "#22c55e"}})
	fig.add_hline(y=50, line_dash="dash", line_color="#eab308", line_width=1, opacity=0.5, annotation_text="Warning", annotation_position="right", annotation={"font": {"size": 9, "color": "#eab308"}})
	fig.add_hline(y=70, line_dash="dash", line_color="#f97316", line_width=1, opacity=0.5, annotation_text="Threat", annotation_position="right", annotation={"font": {"size": 9, "color": "#f97316"}})
	fig.add_hline(y=85, line_dash="dash", line_color="#ef4444", line_width=1, opacity=0.5, annotation_text="Critical", annotation_position="right", annotation={"font": {"size": 9, "color": "#ef4444"}})
	if probs:
		peak_idx = probs.index(max(probs))
		peak_val = probs[peak_idx]
		peak_time = timestamps[peak_idx]
		peak_color = "#ef4444" if peak_val >= 85 else ("#f97316" if peak_val >= 70 else "#eab308")
		fig.add_annotation(x=peak_time, y=peak_val, text=f"Peak: {peak_val:.0f}%", showarrow=True, arrowhead=2, arrowsize=0.7, arrowcolor=peak_color, ax=0, ay=-40, font={"size": 10, "color": peak_color})
	fig.update_layout(paper_bgcolor=BACKGROUND, plot_bgcolor=BACKGROUND, font={"color": TEXT_PRIMARY, "size": 11}, margin={"l": 50, "r": 20, "t": 10, "b": 50}, height=350, xaxis={"title": "Time", "gridcolor": SURFACE, "linecolor": SURFACE, "tickfont": {"color": TEXT_SECONDARY, "size": 9}}, yaxis={"title": "Probability (%)", "range": [0, 100], "gridcolor": SURFACE, "linecolor": SURFACE, "tickfont": {"color": TEXT_SECONDARY, "size": 9}}, legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1, "font": {"size": 9, "color": TEXT_SECONDARY}}, hoverlabel={"bgcolor": SURFACE, "font": {"color": TEXT_PRIMARY, "size": 11}})
	st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
