"""Upload Zone component."""

import streamlit as st

from dashboard.config import ACCENT_BLUE, BACKGROUND, BORDER_LIGHT, SAFE_GREEN, SURFACE, TEXT_MUTED, TEXT_SECONDARY, TEXT_PRIMARY
from dashboard.utils.helpers import validate_file


def render_upload_zone():
	"""Render drag-and-drop file upload zone."""
	st.markdown('<div class="upload-zone"><div class="upload-icon">📁</div><div class="upload-title">Drop your network capture file here</div><div class="upload-subtitle">or click to browse</div><div class="upload-formats"><span class="format-badge">📦 PCAP</span><span class="format-badge">📦 PCAPNG</span><span class="format-badge">📊 CSV</span></div><div style="margin-top:0.75rem;font-size:0.7rem;color:#64748b;">Maximum file size: 500 MB</div></div>', unsafe_allow_html=True)
	uploaded = st.file_uploader("Upload PCAP or CSV file", type=["pcap", "pcapng", "csv"], label_visibility="collapsed", accept_multiple_files=False)
	if uploaded is not None:
		is_valid, error_msg = validate_file(uploaded)
		if is_valid:
			st.success(f"✅ **{uploaded.name}** — {uploaded.size / (1024*1024):.1f} MB uploaded.")
			return uploaded
		else:
			st.error(f"❌ {error_msg}")
			return None
	return None
