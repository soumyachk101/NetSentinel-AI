"""About page for NetSentinel AI SOC Command Center."""

import datetime

import streamlit as st

from dashboard.config import (
	ACCENT_BLUE,
	BACKGROUND,
	BORDER,
	MITRE_PURPLE,
	SAFE_GREEN,
	SURFACE,
	TEXT_PRIMARY,
	TEXT_SECONDARY,
	TEXT_MUTED,
	THREAT_ORANGE,
	WARNING_YELLOW,
)


def render() -> None:
	"""Render the About page."""

	st.markdown(
		'<div class="netsentinel-header">'
		'<div class="logo-section">'
		'<div class="logo-icon">🛡️</div>'
		'<div>'
		'<div class="logo-text">Net<span>Sentinel</span> AI</div>'
		'<div class="logo-subtitle">About</div>'
		'</div>'
		'</div>'
		'</div>',
		unsafe_allow_html=True,
	)

	col1, col2 = st.columns(2)

	with col1:
		st.markdown(
			'<div class="section-card">'
			'<div class="section-title">'
			'<span class="title-icon">📋</span>'
			'Project Overview'
			'</div>'
			f'<div style="color:{TEXT_SECONDARY};font-size:0.85rem;line-height:1.7;">'
			f'<strong style="color:{TEXT_PRIMARY};">NetSentinel AI</strong> is an AI-powered network attack'
			f'forecasting system for Smart India Hackathon 2025 (SIH26153).'
			f'It uses deep learning to analyze network traffic, predict attack progression'
			f'through the MITRE ATT&CK framework, and provide actionable intelligence.'
			f'</div></div>',
			unsafe_allow_html=True,
		)

		st.markdown(
			f'<div class="section-card" style="margin-top:1rem;">'
			f'<div class="section-title">'
			f'<span class="title-icon">⚙️</span>'
			f'How It Works'
			f'</div>'
			f'<div style="color:{TEXT_SECONDARY};font-size:0.85rem;line-height:1.7;">'
			f'<strong style="color:{TEXT_PRIMARY};">1. Data Ingestion:</strong>'
			f'Upload PCAP or CSV files containing network flow data.<br><br>'
			f'<strong style="color:{TEXT_PRIMARY};">2. Feature Extraction:</strong>'
			f'Extract 60+ features per flow window including duration, bytes per second,'
			f'port entropy, packet statistics, and protocol features.<br><br>'
			f'<strong style="color:{TEXT_PRIMARY};">3. Model Inference:</strong>'
			f'A Transformer-based model predicts MITRE ATT&CK stages and'
			f'infiltration probability.<br><br>'
			f'<strong style="color:{TEXT_PRIMARY};">4. Explainability:</strong>'
			f'SHAP values and attention maps explain why the model made each prediction.'
			f'</div></div>',
			unsafe_allow_html=True,
		)

	with col2:
		st.markdown(
			'<div class="section-card">'
			'<div class="section-title">'
			'<span class="title-icon">🛠️</span>'
			'Tech Stack'
			'</div>',
			unsafe_allow_html=True,
		)

		tech_items = [
			("🐍 Python 3.10+", "Primary language"),
			("🧠 PyTorch", "Deep learning framework"),
			("🤗 Transformers", "Pre-trained models"),
			("📊 Plotly", "Interactive charts"),
			("🌐 Streamlit", "Web dashboard framework"),
			("🕸️ streamlit-agraph", "Network topology"),
			("🔌 FastAPI", "Backend API"),
			("📦 pandas / numpy", "Data processing"),
		]

		for tech, desc in tech_items:
			st.markdown(
				f'<div style="display:flex;align-items:center;gap:0.75rem;'
				f'padding:0.5rem 0;border-bottom:1px solid {BORDER};'
				f'font-size:0.85rem;">'
				f'<span style="font-weight:600;color:{TEXT_PRIMARY};min-width:180px;">{tech}</span>'
				f'<span style="color:{TEXT_MUTED};">{desc}</span>'
				f'</div>',
				unsafe_allow_html=True,
			)

		st.markdown("</div>", unsafe_allow_html=True)

		st.markdown(
			f'<div class="section-card" style="margin-top:1rem;">'
			f'<div class="section-title">'
			f'<span class="title-icon">🎯</span>'
			f'MITRE ATT&CK Stages'
			f'</div>',
			unsafe_allow_html=True,
		)

		mitre_stages_display = [
			("🟢 Normal", "No attack detected — traffic appears benign"),
			("🔵 Reconnaissance", "Adversary gathering information about the target"),
			("🟡 Initial Access", "Adversary gaining foothold in the network"),
			("🟠 Lateral Movement", "Adversary moving through the network"),
			("🔴 Command & Control", "Adversary communicating with compromised systems"),
			("🟣 Exfiltration", "Adversary stealing data from the network"),
		]

		for stage, desc in mitre_stages_display:
			st.markdown(
				f'<div style="display:flex;align-items:center;gap:0.75rem;'
				f'padding:0.4rem 0;font-size:0.85rem;">'
				f'<span style="min-width:160px;font-weight:500;">{stage}</span>'
				f'<span style="color:{TEXT_MUTED};">{desc}</span>'
				f'</div>',
				unsafe_allow_html=True,
			)

		st.markdown("</div>", unsafe_allow_html=True)

	st.markdown(
		f'<div class="section-card" style="margin-top:1rem;">'
		f'<div class="section-title">'
		f'<span class="title-icon">🏆</span>'
		f'Smart India Hackathon 2025'
		f'</div>'
		f'<div style="color:{TEXT_SECONDARY};font-size:0.85rem;line-height:1.7;">'
		f'<strong style="color:{TEXT_PRIMARY};">Problem ID:</strong> SIH26153<br>'
		f'<strong style="color:{TEXT_PRIMARY};">Title:</strong> AI-based Network Attack Forecasting from Network Traffic Data<br>'
		f'<strong style="color:{TEXT_PRIMARY};">Goal:</strong> Build an intelligent system that predicts'
		f'cyber attacks before they cause damage, enabling proactive defense.'
		f'</div></div>',
		unsafe_allow_html=True,
	)
