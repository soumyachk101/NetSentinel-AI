"""History page - past analysis sessions."""

import datetime

import pandas as pd
import streamlit as st

from dashboard.config import (
	BACKGROUND,
	CRITICAL_RED,
	SURFACE,
	TEXT_MUTED,
	TEXT_PRIMARY,
	TEXT_SECONDARY,
)


def render() -> None:
	"""Render the analysis history page."""

	st.markdown(
		'<div class="netsentinel-header">'
		'<div class="logo-section">'
		'<div class="logo-icon">🛡️</div>'
		'<div>'
		'<div class="logo-text">Net<span>Sentinel</span> AI</div>'
		'<div class="logo-subtitle">Analysis History</div>'
		'</div>'
		'</div>'
		'</div>',
		unsafe_allow_html=True,
	)

	sessions = st.session_state.get("history_sessions", [])

	current = st.session_state.get("analysis_results")
	if current:
		sessions.insert(
			0,
			{
				"id": current.get("session_id", ""),
				"filename": current.get("filename", "Current Session"),
				"date": current.get("timestamp", datetime.datetime.now().isoformat()),
				"threat_level": current.get("threat_level", {}).get("label", "—"),
				"probability": current.get("threat_level", {}).get("probability", 0.0),
				"flow_count": len(current.get("flagged_flows", [])),
				"processing_time": current.get("processing_time", "—"),
			},
		)

	if not sessions:
		st.markdown(
			f'<div style="text-align:center;padding:4rem 2rem;color:{TEXT_MUTED};">'
			f'<div style="font-size:3rem;margin-bottom:1rem;">📭</div>'
			f'<h3 style="color:{TEXT_SECONDARY};">No Analysis History</h3>'
			f'<p>Upload a file or run demo mode to see your analysis history.</p>'
			f'</div>',
			unsafe_allow_html=True,
		)
		return

	st.caption(f"Showing {len(sessions)} session(s)")

	st.markdown("<div style='margin-top:1rem;display:flex;flex-direction:column;gap:0.75rem;'>", unsafe_allow_html=True)

	for session in sessions:
		date_str = session.get("date", "")
		try:
			dt = datetime.datetime.fromisoformat(date_str)
			display_date = dt.strftime("%b %d, %Y — %I:%M %p")
		except Exception:
			display_date = date_str[:16] if date_str else "Unknown"

		threat = str(session.get("threat_level", "—")).lower()
		if threat in ("critical", "threat"):
			threat_color = "#ef4444"
		elif threat == "warning":
			threat_color = "#eab308"
		else:
			threat_color = "#22c55e"

		st.markdown(
			f'<div class="session-card">'
			f'<div class="session-header">'
			f'<div>'
			f'<div class="session-filename">📄 {session.get("filename", "Unknown")}</div>'
			f'<div class="session-meta" style="margin-top:0.3rem;">'
			f'<span>🕒 {display_date}</span>'
			f'<span>📊 {session.get("flow_count", 0):,} flows</span>'
			f'<span>⏱️ {session.get("processing_time", "—")}</span>'
			f'</div>'
			f'</div>'
			f'<span class="badge badge-{threat}" style="background:{threat_color}20;color:{threat_color};">{threat}</span>'
			f'</div>'
			f'</div>',
			unsafe_allow_html=True,
		)

		col1, col2 = st.columns([5, 1])
		with col1:
			if st.button("View", key=f"view_{session.get('id', '')}", use_container_width=True):
				from dashboard.utils.helpers import generate_full_mock_results
				st.session_state["analysis_results"] = generate_full_mock_results()
				st.session_state["current_session"] = session.get("id", "")
				st.rerun()
		with col2:
			if st.button("🗑️", key=f"del_{session.get('id', '')}", use_container_width=True):
				sessions_list = st.session_state.get("history_sessions", [])
				st.session_state["history_sessions"] = [s for s in sessions_list if s.get("id") != session.get("id", "")]
				st.rerun()

	st.markdown("</div>", unsafe_allow_html=True)
