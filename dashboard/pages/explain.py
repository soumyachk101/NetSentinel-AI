"""Explainability deep-dive page."""

import streamlit as st

from dashboard.components.feature_importance import render_feature_importance
from dashboard.config import (
	MITRE_COLORS,
	MITRE_STAGES,
	MITRE_TECHNIQUES,
	SAFE_GREEN,
	SURFACE,
	TEXT_MUTED,
	TEXT_PRIMARY,
	TEXT_SECONDARY,
)
from dashboard.utils.helpers import get_threat_color, get_threat_label


def render() -> None:
	st.markdown(
		'<div class="netsentinel-header">'
		'<div class="logo-section">'
		'<div class="logo-icon">🛡️</div>'
		'<div>'
		'<div class="logo-text">Net<span>Sentinel</span> AI</div>'
		'<div class="logo-subtitle">Explainability Deep-Dive</div>'
		'</div>'
		'</div>'
		'</div>',
		unsafe_allow_html=True,
	)

	results = st.session_state.get("analysis_results")
	if not results:
		st.markdown(
			f'<div style="text-align:center;padding:4rem 2rem;color:{TEXT_MUTED};">'
			f'<div style="font-size:3rem;margin-bottom:1rem;">📊</div>'
			f'<h3 style="color:{TEXT_SECONDARY};">No Analysis Results</h3>'
			f'<p>Run an analysis first to view detailed explainability.</p>'
			f'</div>',
			unsafe_allow_html=True,
		)
		return

	threat_level = results.get("threat_level", {})
	prob = threat_level.get("probability", 0.0)
	label = threat_level.get("label", "SAFE")
	shap_values = results.get("shap_values", {})
	flagged = results.get("flagged_flows", [])
	predictions = results.get("predictions", {}).get("timeline", [])

	color = get_threat_color(prob)
	st.markdown(
		f'<div style="background:linear-gradient(135deg,{color}15,{color}05);'
		f'border:1px solid {color}40;border-radius:0.75rem;'
		f'padding:1.25rem 1.5rem;margin-bottom:1.5rem;'
		f'display:flex;align-items:center;gap:1rem;">'
		f'<div style="font-size:2.5rem;">⚠️</div>'
		f'<div>'
		f'<div style="font-size:1.1rem;font-weight:700;color:{TEXT_PRIMARY};">'
		f'{label} Threat Level — {prob*100:.1f}%</div>'
		f'<div style="font-size:0.85rem;color:{TEXT_SECONDARY};margin-top:0.25rem;">'
		f'Current attack stage: <strong>{results.get("metrics", {}).get("attack_stage", "Unknown")}</strong>'
		f'</div></div></div>',
		unsafe_allow_html=True,
	)

	tab1, tab2, tab3 = st.tabs(["📊 SHAP Analysis", "🎯 MITRE Techniques", "🔍 Flow Drill-Down"])

	with tab1:
		st.markdown(
			f'<div style="margin-bottom:1rem;color:{TEXT_SECONDARY};font-size:0.85rem;">'
			f'SHAP values show how each feature contributes to the model prediction.'
			f'</div>',
			unsafe_allow_html=True,
		)
		if shap_values:
			render_feature_importance(shap_values)

		st.markdown(
			'<div class="section-card" style="margin-top:1rem;">'
			'<div class="section-title">'
			'<span class="title-icon">📋</span>'
			'Feature Contribution Summary'
			'</div>',
			unsafe_allow_html=True,
		)

		sorted_feats = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)
		for name, val in sorted_feats[:8]:
			sign = "+" if val >= 0 else ""
			color = "#ef4444" if val >= 0 else "#3b82f6"
			bar_width = min(abs(val) * 500, 100)
			pretty = name.replace("_", " ").title()
			st.markdown(
				f'<div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.5rem;">'
				f'<span style="width:140px;font-size:0.8rem;color:{TEXT_PRIMARY};flex-shrink:0;">{pretty}</span>'
				f'<div style="flex:1;background:{SURFACE};border-radius:4px;height:20px;overflow:hidden;">'
				f'<div style="width:{bar_width}%;background:{color}30;height:100%;border-radius:4px;border-left:3px solid {color};"></div>'
				f'</div>'
				f'<span style="font-size:0.8rem;font-weight:600;color:{color};width:80px;text-align:right;">{sign}{val:.4f}</span>'
				f'</div>',
				unsafe_allow_html=True,
			)

		st.markdown("</div>", unsafe_allow_html=True)

	with tab2:
		st.markdown(
			f'<div style="margin-bottom:1rem;color:{TEXT_SECONDARY};font-size:0.85rem;">'
			f'MITRE ATT&CK techniques observed during this analysis session.'
			f'</div>',
			unsafe_allow_html=True,
		)

		current_stage_idx = 0
		if predictions:
			current_stage_idx = predictions[-1].get("stage_index", 0)

		for i, stage in enumerate(MITRE_STAGES):
			techniques = MITRE_TECHNIQUES.get(stage, [])
			color = MITRE_COLORS[i]
			is_current = i == current_stage_idx

			with st.expander(
				f"{'🔽' if is_current else '▶'} {stage} — {len(techniques)} techniques",
				expanded=is_current,
			):
				if is_current:
					st.markdown(
						f'<div style="padding:0.5rem 1rem;background:{color}15;'
						f'border-left:3px solid {color};border-radius:0.5rem;'
						f'margin-bottom:1rem;font-size:0.85rem;color:{TEXT_PRIMARY};">'
						f'<strong>Current predicted stage</strong> — indicators consistent with this phase.'
						f'</div>',
						unsafe_allow_html=True,
					)

				tech_names = {
					"T1595": "Active Scanning",
					"T1592": "Gather Victim Host Information",
					"T1046": "Network Service Scanning",
					"T1566": "Phishing",
					"T1190": "Exploit Public-Facing Application",
					"T1078": "Valid Accounts",
					"T1021": "Remote Services",
					"T1020": "Automated Exfiltration",
					"T1570": "Lateral Tool Transfer",
					"T1071": "Application Layer Protocol",
					"T1105": "Ingress Tool Transfer",
					"T1059": "Command and Scripting Interpreter",
					"T1041": "Exfiltration Over C2 Channel",
					"T1048": "Exfiltration Over Alternative Protocol",
					"T1567": "Exfiltration Over Web Service",
				}
				tech_descs = {
					"T1595": "Adversaries may scan victim networks to gather information.",
					"T1592": "Adversaries may gather information about victim hosts.",
					"T1046": "Adversaries may scan for open network services.",
					"T1566": "Adversaries may use phishing for initial access.",
					"T1190": "Adversaries may exploit public-facing applications.",
					"T1078": "Adversaries may use valid accounts.",
					"T1021": "Adversaries may use remote services for lateral movement.",
					"T1020": "Adversaries may automatically exfiltrate data.",
					"T1570": "Adversaries may transfer tools between systems.",
					"T1071": "Adversaries may use application layer protocols for C2.",
					"T1105": "Adversaries may transfer tools to victim systems.",
					"T1059": "Adversaries may use scripting interpreters.",
					"T1041": "Adversaries may exfiltrate data over C2 channels.",
					"T1048": "Adversaries may exfiltrate over alternative protocols.",
					"T1567": "Adversaries may exfiltrate data over web services.",
				}

				for tid in techniques:
					name = tech_names.get(tid, tid)
					desc = tech_descs.get(tid, "MITRE ATT&CK technique.")
					st.markdown(
						f'<div class="technique-card" style="margin-bottom:0.5rem;">'
						f'<div class="technique-id" style="color:{color};">{tid}</div>'
						f'<div class="technique-name">{name}</div>'
						f'<div class="technique-desc">{desc}</div>'
						f'</div>',
						unsafe_allow_html=True,
					)

	with tab3:
		if not flagged:
			st.info("No flagged flows to drill down into.")
			return

		st.markdown(
			f'<div style="margin-bottom:1rem;color:{TEXT_SECONDARY};font-size:0.85rem;">'
			f'Select a flagged flow to see detailed explanation.'
			f'</div>',
			unsafe_allow_html=True,
		)

		flow_options = {
			f"{f['flow_id']} — {f['source_ip']} → {f['destination_ip']} ({f['attack_stage']}, {f['probability']:.0%})": i
			for i, f in enumerate(flagged)
		}

		selected = st.selectbox(
			"Select a flagged flow",
			options=list(flow_options.keys()),
			label_visibility="collapsed",
		)

		if selected:
			idx = flow_options[selected]
			flow = flagged[idx]

			col1, col2 = st.columns(2)
			with col1:
				st.markdown(
					'<div class="section-card">'
					'<div class="section-title">📡 Flow Details</div>'
					f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:0.75rem;font-size:0.85rem;">'
					f'<div><span style="color:{TEXT_MUTED};">Source:</span><br><strong>{flow["source_ip"]}</strong></div>'
					f'<div><span style="color:{TEXT_MUTED};">Destination:</span><br><strong>{flow["destination_ip"]}</strong></div>'
					f'<div><span style="color:{TEXT_MUTED};">Port:</span><br><strong>{flow["port"]}</strong></div>'
					f'<div><span style="color:{TEXT_MUTED};">Protocol:</span><br><strong>{flow["protocol"]}</strong></div>'
					f'<div><span style="color:{TEXT_MUTED};">Stage:</span><br><strong>{flow["attack_stage"]}</strong></div>'
					f'<div><span style="color:{TEXT_MUTED};">Time:</span><br><strong>{flow.get("timestamp", "—")[:19]}</strong></div>'
					f'</div></div>',
					unsafe_allow_html=True,
				)

			with col2:
				fc = get_threat_color(flow["probability"])
				st.markdown(
					'<div class="section-card">'
					'<div class="section-title">⚠️ Risk Assessment</div>'
					f'<div style="text-align:center;padding:1rem;">'
					f'<div style="font-size:2.5rem;font-weight:700;color:{fc};">{flow["probability"]*100:.1f}%</div>'
					f'<div style="color:{TEXT_MUTED};font-size:0.85rem;margin-top:0.25rem;">'
					f'Probability of malicious intent'
					f'</div></div></div>',
					unsafe_allow_html=True,
				)

			st.markdown(
				f'<div class="section-card" style="margin-top:1rem;">'
				f'<div class="section-title">'
				f'<span class="title-icon">🎯</span>'
				f'Top Contributing Feature'
				f'</div>'
				f'<div style="display:flex;align-items:center;gap:1rem;'
				f'padding:0.75rem 1rem;background:{SURFACE};border-radius:0.5rem;">'
				f'<span style="font-size:1.5rem;">🔑</span>'
				f'<div>'
				f'<div style="font-weight:600;color:{TEXT_PRIMARY};font-size:0.9rem;">'
				f'{flow.get("top_feature", "Unknown").replace("_", " ").title()}'
				f'</div>'
				f'<div style="font-size:0.75rem;color:{TEXT_MUTED};">'
				f'Strongest influence on risk prediction.'
				f'</div></div></div></div>',
				unsafe_allow_html=True,
			)
