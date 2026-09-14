"""
NetSentinel AI - SOC Command Center
Main Streamlit application entry point.
"""

import os
import sys

import streamlit as st

# Ensure project root is in sys.path so dashboard and configs are importable
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from dashboard.config import (
 LAYOUT,
 PAGE_ICON,
 PAGE_TITLE,
)
from dashboard.styles import inject_css
from dashboard.utils.helpers import generate_full_mock_results

# ---- Page Configuration ----
st.set_page_config(
 page_title=PAGE_TITLE,
 page_icon=PAGE_ICON,
 layout=LAYOUT,
 initial_sidebar_state="expanded",
 menu_items={
 "Get Help": "https://github.com/team-netsentinel/ai-attack-forecasting",
 "Report a bug": "https://github.com/team-netsentinel/ai-attack-forecasting/issues",
 "About": "NetSentinel AI - AI-based Network Attack Forecasting\n"
 "Developed for Smart India Hackathon 2025 (SIH26153)\n"
 "Copyright (c) 2025 Team NetSentinel",
 },
)

# ---- CSS Injection ----
# ---- Session State Initialization ----
_defaults = {
    "current_page": "analyze",
    "analysis_results": None,
    "current_session": None,
    "uploaded_file": None,
    "history_sessions": [],
    "demo_mode": True,
    "processing": False,
}


def _render_sidebar() -> None:
    """Render the sidebar navigation and controls."""
    # Logo / brand
    st.markdown(
        """
        <div style="
            padding: 1rem 0.75rem 1.5rem;
            border-bottom: 1px solid #1e2a3a;
            margin-bottom: 1rem;
        ">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.5rem;">🛡️</span>
                <span style="font-size: 1rem; font-weight: 700; color: #e2e8f0;">NetSentinel</span>
            </div>
            <div style="font-size: 0.65rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.1em; margin-top: 0.25rem; padding-left: 2rem;">
                SOC Command Center
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Navigation
    pages = [
        ("analyze", "🎯", "Analyze", "Main analysis dashboard"),
        ("history", "📜", "History", "Past analysis sessions"),
        ("explain", "🔬", "Explain", "Prediction explainability"),
        ("about", "ℹ️", "About", "About this project"),
    ]

    current_page = st.session_state.get("current_page", "analyze")

    for page_id, icon, title, desc in pages:
        is_active = current_page == page_id
        if st.button(
            f"{icon} **{title}**",
            key=f"nav_{page_id}",
            help=desc,
            use_container_width=True,
        ):
            st.session_state["current_page"] = page_id
            st.rerun()

    st.markdown('<div class="nav-section">', unsafe_allow_html=True)
    st.markdown('<div class="nav-section-title">Session</div>', unsafe_allow_html=True)

    if st.session_state.get("analysis_results"):
        st.markdown(
            '<div style="padding: 0.5rem 0.75rem; background: rgba(34,197,94,0.08); border: 1px solid rgba(34,197,94,0.2); border-radius: 0.5rem; font-size: 0.75rem; color: #94a3b8;"><span style="color: #22c55e;">●</span> Active session</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="padding: 0.5rem 0.75rem; background: rgba(148,163,184,0.05); border: 1px solid #1e2a3a; border-radius: 0.5rem; font-size: 0.75rem; color: #64748b;">No active session</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="nav-section">', unsafe_allow_html=True)
    st.markdown('<div class="nav-section-title">Settings</div>', unsafe_allow_html=True)

    demo_mode = st.checkbox(
        "Demo Mode",
        value=st.session_state.get("demo_mode", True),
        help="Use mock data for demonstration",
    )
    st.session_state["demo_mode"] = demo_mode

    if st.button("🔄 New Analysis", use_container_width=True, key="new_analysis_btn"):
        st.session_state["analysis_results"] = None
        st.session_state["current_session"] = None
        st.session_state["uploaded_file"] = None
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ---- Initialize and Run ----
inject_css()

for key, default in _defaults.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---- Sidebar Navigation ----
with st.sidebar:
    _render_sidebar()

# ---- Page Routing ----
page = st.session_state.get("current_page", "analyze")

if page == "analyze":
    from dashboard.pages.analyze import render as render_analyze
    render_analyze()
elif page == "history":
    from dashboard.pages.history import render as render_history
    render_history()
elif page == "explain":
    from dashboard.pages.explain import render as render_explain
    render_explain()
elif page == "about":
    from dashboard.pages.about import render as render_about
    render_about()
else:
    st.error(f"Unknown page: {page}")
