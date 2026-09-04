"""MITRE ATT&CK Stage Timeline component."""

import streamlit as st

from dashboard.config import (
	MITRE_COLORS,
	MITRE_STAGE_COLORS,
	MITRE_STAGES,
	MITRE_TECHNIQUES,
	SAFE_GREEN,
	SURFACE,
	TEXT_MUTED,
	TEXT_SECONDARY,
	TEXT_PRIMARY,
)


def render_mitre_timeline(predictions: list, current_stage: str = "Normal") -> None:
    """Render MITRE ATT&CK stage prediction timeline."""
    if not predictions:
        st.info("No MITRE predictions available.")
        return

    stage_counts = [0] * len(MITRE_STAGES)
    for p in predictions:
        idx = p.get("stage_index", 0)
        if 0 <= idx < len(stage_counts):
            stage_counts[idx] += 1

    total = sum(stage_counts) or 1
    max_count = max(stage_counts) or 1

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title"><span class="title-icon">🎯</span> MITRE ATT&CK Stage Prediction</div>', unsafe_allow_html=True)

    current_idx = MITRE_STAGES.index(current_stage) if current_stage in MITRE_STAGES else -1

    for i, stage in enumerate(MITRE_STAGES):
        count = stage_counts[i]
        bar_width = (count / max_count) * 100
        color = MITRE_COLORS[i]
        is_current = (i == current_idx)
        row_class = "active" if is_current else "predicted"
        techniques = MITRE_TECHNIQUES.get(stage, [])
        tech_badges = " ".join(f'<span style="font-size:0.65rem;color:#64748b;font-family:monospace;">{t}</span>' for t in techniques)

        st.markdown(
            f'<div class="mitre-stage-row {row_class}">'
            f'<div class="mitre-stage-indicator" style="background: {color};"></div>'
            f'<div class="mitre-stage-name">{stage}</div>'
            f'<div class="mitre-techniques">{tech_badges}</div>'
            f'<div style="font-size:0.75rem;color:#64748b;min-width:3rem;text-align:right;">{count}</div>'
            f'</div>'
            f'<div class="mitre-stage-bar"><div class="mitre-stage-bar-fill" style="width:{bar_width}%;background:{color};"></div></div>',
            unsafe_allow_html=True,
        )

        if is_current:
            pct_of_total = (stage_counts[i] / total) * 100
            st.markdown(
                f'<div style="margin-top:0.75rem;padding:0.6rem 1rem;background:{color}15;border:1px solid {color}40;border-radius:0.5rem;display:flex;align-items:center;gap:0.75rem;">'
                f'<span style="color:{color};font-size:1rem;">⚠️</span>'
                f'<span style="font-size:0.8rem;color:#e2e8f0;font-weight:500;">Current Stage: <strong>{stage}</strong></span>'
                f'<span style="margin-left:auto;font-size:0.7rem;color:#64748b;">{pct_of_total:.0f}% of predictions</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Timeline slider label
    st.markdown(
        f'<div style="margin-top:0.75rem;font-size:0.75rem;color:#94a3b8;">'
        f'Showing <strong style="color:#e2e8f0;">{len(predictions)}</strong> prediction windows across the capture period.'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)
