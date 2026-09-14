"""Feature Importance component."""

import plotly.graph_objects as go
import streamlit as st

from dashboard.config import BACKGROUND, CRITICAL_RED, SAFE_GREEN, SURFACE, TEXT_MUTED, TEXT_SECONDARY, TEXT_PRIMARY, THREAT_ORANGE, WARNING_YELLOW


def render_feature_importance(shap_values: dict, top_n: int = 10) -> None:
	"""Render horizontal bar chart of SHAP feature importance."""
	if not shap_values:
		st.info("No SHAP values available.")
		return
	sorted_features = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)[:top_n]
	feature_names = [f[0] for f in sorted_features]
	values = [f[1] for f in sorted_features]
	bar_colors = ["#3b82f6" if v < 0 else "#ef4444" for v in values]
	pretty_names = []
	for name in feature_names:
		pretty = name.replace("_", " ").title()
		if len(pretty) > 25:
			pretty = pretty[:23] + ".."
		pretty_names.append(pretty)
	fig = go.Figure()
	fig.add_trace(go.Bar(x=values, y=pretty_names, orientation="h", marker={"color": bar_colors, "line": {"color": SURFACE, "width": 1}}, hovertemplate="<b>%{y}</b><br>SHAP Value: %{x:.4f}<extra></extra>", text=[f"{v:+.4f}" for v in values], textposition="outside", textfont={"size": 9, "color": TEXT_SECONDARY}))
	fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={"color": TEXT_PRIMARY, "size": 11}, margin={"l": 120, "r": 80, "t": 10, "b": 30}, height=max(300, len(sorted_features) * 28), xaxis={"title": "SHAP Value", "gridcolor": SURFACE, "linecolor": SURFACE, "tickfont": {"color": TEXT_SECONDARY, "size": 9}}, yaxis={"title": "", "tickfont": {"color": TEXT_PRIMARY, "size": 10}, "linecolor": SURFACE}, bargap=0.35)
	fig.add_vline(x=0, line_dash="solid", line_color=TEXT_MUTED, line_width=1)
	st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
	col1, col2 = st.columns(2)
	with col1:
		st.markdown('<span style="color:#ef4444;font-size:0.75rem;">Positive -> Increases Risk</span>', unsafe_allow_html=True)
	with col2:
		st.markdown('<span style="color:#3b82f6;font-size:0.75rem;">Negative -> Decreases Risk</span>', unsafe_allow_html=True)
