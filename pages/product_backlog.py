"""
Product Backlog page — shows all feedback submissions as a sortable table.
Full implementation coming on Day 2.
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.storage import load_feedback

st.set_page_config(page_title="Product Backlog — CRE AgentOS", page_icon="🏢", layout="wide")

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

st.markdown("## 📋 Product Backlog")
st.markdown("All feedback submissions from agent sessions, classified and prioritized.")
st.markdown("---")

df = load_feedback()

if df.empty:
    st.info("No feedback submitted yet. Use the 'Help us improve' section after running any agent.")
else:
    st.dataframe(df, use_container_width=True)
