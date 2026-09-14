"""CSS injection module for NetSentinel AI dashboard."""
import os
import streamlit as st

def inject_css() -> None:
    """Inject custom CSS into the Streamlit app."""
    css_path = os.path.join(os.path.dirname(__file__), "styles.css")
    with open(css_path, "r") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
