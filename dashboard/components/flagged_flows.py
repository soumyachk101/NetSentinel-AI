"""Flagged Flows Table component."""

import io
import pandas as pd
import streamlit as st

from dashboard.config import BACKGROUND, BORDER, CRITICAL_RED, SAFE_GREEN, SURFACE, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, THREAT_ORANGE, WARNING_YELLOW
from dashboard.utils.helpers import export_to_csv, get_threat_color, get_threat_label


def render_flagged_flows(flows: list, page_size: int = 10) -> None:
	"""Render sortable flagged flows table with export."""
	if not flows:
		st.info("No flagged flows to display.")
		return
	st.markdown('<div class="section-card">', unsafe_allow_html=True)
	st.markdown('<div class="section-title"><span class="title-icon">⚠️</span> Flagged Flows</div>', unsafe_allow_html=True)
	df = pd.DataFrame(flows)
	display_cols = {"source_ip": "Source IP", "destination_ip": "Destination IP", "port": "Port", "protocol": "Protocol", "attack_stage": "Attack Stage", "probability": "Probability", "top_feature": "Top Feature"}
	available_cols = [c for c in display_cols.keys() if c in df.columns]
	df_display = df[available_cols].rename(columns=display_cols)
	total_rows = len(df_display)
	if total_rows > page_size:
		page = st.number_input("Page", min_value=1, max_value=(total_rows + page_size - 1) // page_size, value=1, label_visibility="collapsed")
		start_idx = (page - 1) * page_size
		end_idx = start_idx + page_size
		df_page = df_display.iloc[start_idx:end_idx]
		st.caption(f"Showing {start_idx + 1}-{min(end_idx, total_rows)} of {total_rows} flows")
	else:
		df_page = df_display
	st.dataframe(df_page, use_container_width=True, height=min(400, max(200, (len(df_page) + 1) * 38)), hide_index=True)
	col1, col2, col3 = st.columns([2, 1, 1])
	with col1:
		st.caption(f"Total flagged: **{total_rows}** flows")
	with col2:
		csv_bytes = export_to_csv(flows)
		st.download_button("Export CSV", data=csv_bytes, file_name="flagged_flows.csv", mime="text/csv", use_container_width=True)
	with col3:
		st.download_button("Export JSON", data=pd.DataFrame(flows).to_json(orient="records"), file_name="flagged_flows.json", mime="application/json", use_container_width=True)
	st.markdown("</div>", unsafe_allow_html=True)
