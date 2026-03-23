"""
Saved Analyses page — shows past Property Intelligence Briefs and drift detection.
Full implementation coming on Day 2.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.storage import load_analyses

st.set_page_config(page_title="Saved Analyses — CRE AgentOS", page_icon="🏢", layout="wide")

st.markdown(
    "<style>[data-testid='stSidebarNavItems'] { display: none; }</style>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## 🏢 CRE AgentOS")
    st.markdown("---")
    st.page_link("app.py", label="Home", icon="🏠")
    st.page_link("pages/saved_analyses.py", label="Saved Analyses", icon="📁")
    st.page_link("pages/product_backlog.py", label="Product Backlog", icon="📋")
    st.markdown("---")
    st.caption("Persona-based AI agents for commercial real estate teams.")

st.markdown("## 📁 Saved Analyses")
st.markdown("Past Property Intelligence Briefs with drift detection.")
st.markdown("---")

analyses = load_analyses()

if not analyses:
    st.info("No analyses saved yet. Run a Property Intelligence Brief from the home page.")
else:
    for a in reversed(analyses):
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{a.get('property', 'Unknown property')}**")
                st.caption(f"Analyzed: {a.get('created_at', '—')}  |  ID: {a.get('analysis_id', '—')}")
                signals = a.get("key_signals", {})
                if signals:
                    signal_str = "  ·  ".join(f"{k}: {v}" for k, v in signals.items())
                    st.caption(signal_str)
            with col2:
                st.button(
                    "Check for drift",
                    key=f"drift_{a.get('analysis_id')}",
                    disabled=True,
                    help="Drift detection coming in Day 2",
                )
            st.markdown("---")
