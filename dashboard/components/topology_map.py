"""Network Topology Map component."""

import streamlit as st

from dashboard.config import (
	BACKGROUND,
	BORDER,
	CRITICAL_RED,
	SAFE_GREEN,
	SURFACE,
	TEXT_MUTED,
	TEXT_PRIMARY,
	TEXT_SECONDARY,
	THREAT_ORANGE,
	WARNING_YELLOW,
)


def render_network_topology(nodes: list, edges: list) -> None:
    """Render an interactive network topology graph."""
    try:
        from streamlit_agraph import agraph, Config, Edge, Node
    except ImportError:
        st.warning("streamlit-agraph is required for the topology view. Install with: pip install streamlit-agraph")
        _render_topology_placeholder(len(nodes))
        return

    if not nodes:
        st.info("No topology data available.")
        return

    agraph_nodes = []
    for n in nodes:
        node_id = n.get("id", n.get("label", "unknown"))
        label = n.get("label", n.get("id", "?"))
        title = n.get("title", f"IP: {label}")
        color = n.get("color", "#3b82f6")
        size = min(max(n.get("size", 20), 10), 50)
        node = Node(id=node_id, label=label, title=title, color=color, shape="dot", size=size)
        agraph_nodes.append(node)

    agraph_edges = []
    for e in edges:
        source = e["source"]
        target = e["target"]
        title = e.get("title", "")
        color = e.get("color", "rgba(148,163,184,0.2)")
        width = min(max(e.get("value", 1), 0.5), 5)
        edge = Edge(source=source, target=target, title=title, color=color, width=width)
        agraph_edges.append(edge)

    config = Config(
        width="100%",
        height=420,
        directed=False,
        physics={
            "enabled": True,
            "solver": "forceAtlas2Based",
            "forceAtlas2Based": {
                "gravitationalConstant": -50,
                "centralGravity": 0.01,
                "springLength": 150,
                "springConstant": 0.08,
                "damping": 0.4,
            },
            "stabilization": {"iterations": 150},
        },
        interactions={"hover": True, "tooltipDelay": 200, "zoomView": True, "dragView": True},
    )

    agraph(nodes=agraph_nodes, edges=agraph_edges, config=config)

    # Legend
    st.markdown('<div style="display:flex;gap:1rem;margin-top:0.75rem;flex-wrap:wrap;">', unsafe_allow_html=True)
    legend_items = [
        (SAFE_GREEN, "Low Risk"),
        (WARNING_YELLOW, "Medium Risk"),
        (THREAT_ORANGE, "High Risk"),
        (CRITICAL_RED, "Critical"),
    ]
    for lcolor, llabel in legend_items:
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:0.4rem;font-size:0.75rem;color:{TEXT_MUTED};">'
            f'<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{lcolor};"></span>'
            f'{llabel}</div>',
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)


def _render_topology_placeholder(node_count: int = 0) -> None:
    """Render a CSS-based placeholder when agraph is unavailable."""
    st.markdown(
        f'<div style="'
        f'background: {SURFACE};'
        f'border: 1px dashed {BORDER};'
        f'border-radius: 0.75rem;'
        f'padding: 3rem 2rem;'
        f'text-align: center;'
        f'">'
        f'<div style="font-size: 2.5rem; margin-bottom: 0.75rem;">🌐</div>'
        f'<div style="font-size: 0.9rem; font-weight: 600; color: {TEXT_PRIMARY};">'
        f'Network Topology Map</div>'
        f'<div style="font-size: 0.8rem; color: {TEXT_MUTED}; margin-top: 0.5rem;">'
        f'{node_count} nodes detected — install streamlit-agraph for interactive visualization'
        f'</div>'
        f'<div style="font-size: 0.7rem; color: {TEXT_MUTED}; margin-top: 0.5rem;">'
        f'Nodes = IPs, Edges = Flows, Color = Risk Score'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
