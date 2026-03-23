"""
CRE AgentOS — Main Streamlit application entry point.

This file handles:
- The landing page with persona cards
- Routing to each persona agent (Leasing, Servicing, Broker)
- The Orchestrator (Property Intelligence Brief) — built on Day 2
- Sidebar navigation
"""

import sys
from pathlib import Path

import streamlit as st

# Make sure project root is on the path so imports work from anywhere
sys.path.insert(0, str(Path(__file__).parent))

from agents.feedback import classify_feedback
from agents.leasing import analyze_lease
from agents.servicing import triage_requests
from agents.broker import research_market
from utils.pdf_parser import extract_text_from_upload

# ── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CRE AgentOS",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── GLOBAL STYLES ────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Clean white background, suppress Streamlit default padding */
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }

    /* Hide Streamlit's auto-generated sidebar nav (we use our own) */
    [data-testid="stSidebarNavItems"] { display: none; }

    /* Persona cards */
    .persona-card {
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 24px 20px;
        background: #ffffff;
        height: 200px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .persona-card h3 { margin: 0 0 8px 0; font-size: 1.1rem; color: #1a1a1a; }
    .persona-card p  { margin: 0; font-size: 0.85rem; color: #666; line-height: 1.4; }

    /* Risk severity badges */
    .badge-high   { background: #fee2e2; color: #991b1b; padding: 2px 8px;
                    border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .badge-medium { background: #fef3c7; color: #92400e; padding: 2px 8px;
                    border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .badge-low    { background: #dcfce7; color: #166534; padding: 2px 8px;
                    border-radius: 4px; font-size: 0.75rem; font-weight: 600; }

    /* Urgency badges */
    .badge-p1 { background: #fee2e2; color: #991b1b; padding: 2px 8px;
                border-radius: 4px; font-size: 0.75rem; font-weight: 700; }
    .badge-p2 { background: #fef3c7; color: #92400e; padding: 2px 8px;
                border-radius: 4px; font-size: 0.75rem; font-weight: 600; }
    .badge-p3 { background: #f0f9ff; color: #0369a1; padding: 2px 8px;
                border-radius: 4px; font-size: 0.75rem; font-weight: 600; }

    /* Section dividers */
    .section-divider { border-top: 1px solid #f0f0f0; margin: 1.5rem 0; }

    /* Output panels */
    .output-panel {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 20px;
        background: #fafafa;
        margin-top: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏢 CRE AgentOS")
    st.markdown("---")
    st.page_link("app.py", label="Home", icon="🏠")
    st.page_link("pages/saved_analyses.py", label="Saved Analyses", icon="📁")
    st.page_link("pages/product_backlog.py", label="Product Backlog", icon="📋")
    st.markdown("---")
    st.caption("Persona-based AI agents for commercial real estate teams.")


# ── SESSION STATE INIT ───────────────────────────────────────────────────────
def _init_state():
    defaults = {
        "active_persona": None,
        "leasing_result": None,
        "servicing_result": None,
        "broker_result": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


_init_state()


# ── LANDING PAGE ─────────────────────────────────────────────────────────────
def render_landing():
    st.markdown("# CRE AgentOS")
    st.markdown(
        "A persona-based AI agent platform for commercial real estate teams. "
        "Select a role to get started, or run a full **Property Intelligence Brief** below."
    )
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    st.markdown("### Choose Your Role")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="persona-card">
                <div>
                    <h3>📄 Leasing Agent</h3>
                    <p>Upload a lease document. Get a full risk analysis, flagged clauses,
                    negotiation priorities, and a landlord favorability score.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Select Leasing Agent", key="btn_leasing", use_container_width=True):
            st.session_state.active_persona = "leasing"
            st.rerun()

    with col2:
        st.markdown(
            """
            <div class="persona-card">
                <div>
                    <h3>🔧 Servicing Team</h3>
                    <p>Paste a batch of maintenance requests. Get an urgency-ranked triage queue
                    with vendor assignments, SLAs, and drafted tenant messages.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Select Servicing Team", key="btn_servicing", use_container_width=True):
            st.session_state.active_persona = "servicing"
            st.rerun()

    with col3:
        st.markdown(
            """
            <div class="persona-card">
                <div>
                    <h3>📊 Broker</h3>
                    <p>Enter a market query. Get a live research briefing with vacancy, rents,
                    cap rates, risk signals, and the questions your client will ask.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Select Broker", key="btn_broker", use_container_width=True):
            st.session_state.active_persona = "broker"
            st.rerun()

    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)

    # Orchestrator teaser — full implementation on Day 2
    st.markdown("### Property Intelligence Brief")
    st.markdown(
        "Paste a property description and three agents will run in parallel — "
        "analyzing lease risk, live market data, and operational signals — "
        "then synthesize a unified brief with a Red Team challenge."
    )
    col_input, col_btn = st.columns([4, 1])
    with col_input:
        st.text_area(
            "Property description or deal memo",
            placeholder="Paste a property description here...",
            height=100,
            key="orchestrator_input",
            label_visibility="collapsed",
        )
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Run Analysis", key="btn_orchestrator", use_container_width=True):
            st.info("The Orchestrator will be available tomorrow (Day 2). "
                    "Try a persona agent above to get started.")


# ── LEASING AGENT UI ─────────────────────────────────────────────────────────
def render_leasing():
    if st.button("← Back", key="back_leasing"):
        st.session_state.active_persona = None
        st.session_state.leasing_result = None
        st.rerun()

    st.markdown("## 📄 Leasing Agent")
    st.markdown(
        "Upload a commercial lease PDF. The agent will extract key terms, "
        "flag risk clauses, and give you the top negotiation priorities."
    )

    uploaded = st.file_uploader("Upload lease PDF", type=["pdf"], label_visibility="collapsed")

    if uploaded:
        if st.button("Analyze Lease", key="run_leasing", type="primary"):
            with st.spinner("Reading lease and analyzing clauses..."):
                try:
                    lease_text = extract_text_from_upload(uploaded)
                    result = analyze_lease(lease_text)
                    st.session_state.leasing_result = result
                except ValueError as e:
                    st.session_state.leasing_result = {"success": False, "error": str(e)}

    if st.session_state.leasing_result:
        _render_leasing_output(st.session_state.leasing_result)
        _render_feedback_section("leasing")


def _render_leasing_output(response: dict):
    if not response.get("success"):
        st.error(f"Analysis failed: {response.get('error', 'Unknown error')}")
        return

    r = response["result"]
    summary = r.get("lease_summary", {})
    flags = r.get("risk_flags", [])
    priorities = r.get("negotiation_priorities", [])
    score = r.get("favorability_score", "—")
    explanation = r.get("favorability_explanation", "")

    # Score badge color
    score_color = {"Tenant-favorable": "#fee2e2", "Balanced": "#fef3c7",
                   "Landlord-favorable": "#dcfce7"}.get(score, "#f0f0f0")
    score_text_color = {"Tenant-favorable": "#991b1b", "Balanced": "#92400e",
                        "Landlord-favorable": "#166534"}.get(score, "#333")

    st.markdown(
        f"<div style='display:inline-block; background:{score_color}; color:{score_text_color}; "
        f"padding:6px 14px; border-radius:6px; font-weight:700; font-size:0.95rem; "
        f"margin-bottom:1rem;'>Overall: {score}</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Lease Summary")
        fields = [
            ("Tenant", summary.get("tenant")),
            ("Property", summary.get("property")),
            ("Term", f"{summary.get('term_start')} – {summary.get('term_end')}"),
            ("Base Rent", f"${summary.get('base_rent_psf', '—')}/SF/year"),
            ("Escalation", summary.get("annual_escalation")),
            ("Renewal Options", summary.get("renewal_options")),
            ("TI Allowance", f"${summary.get('ti_allowance_psf', '—')}/SF"),
            ("CAM", summary.get("cam_structure")),
        ]
        for label, value in fields:
            if value:
                st.markdown(f"**{label}:** {value}")

        if explanation:
            st.markdown("---")
            st.caption(explanation)

    with col2:
        st.markdown("#### Risk Flags")
        for flag in flags:
            sev = flag.get("severity", "LOW").upper()
            badge_class = {"HIGH": "badge-high", "MEDIUM": "badge-medium", "LOW": "badge-low"}.get(
                sev, "badge-low"
            )
            st.markdown(
                f"<span class='{badge_class}'>{sev}</span> **{flag.get('clause', '')}**",
                unsafe_allow_html=True,
            )
            st.markdown(f"<small>{flag.get('description', '')}</small>", unsafe_allow_html=True)
            st.caption(f"Market standard: {flag.get('market_standard', '')}")
            st.markdown("---")

    if priorities:
        st.markdown("#### Top 3 Negotiation Priorities")
        for i, p in enumerate(priorities[:3], 1):
            st.markdown(f"**{i}.** {p}")


# ── SERVICING AGENT UI ───────────────────────────────────────────────────────
def render_servicing():
    if st.button("← Back", key="back_servicing"):
        st.session_state.active_persona = None
        st.session_state.servicing_result = None
        st.rerun()

    st.markdown("## 🔧 Servicing Team")
    st.markdown(
        "Paste your maintenance requests below — CSV content, a numbered list, "
        "or plain descriptions. The agent will triage by urgency and draft tenant messages."
    )

    requests_text = st.text_area(
        "Maintenance requests",
        height=200,
        placeholder="Paste maintenance requests here...",
        label_visibility="collapsed",
        key="servicing_input",
    )

    if st.button("Triage Requests", key="run_servicing", type="primary"):
        if not requests_text.strip():
            st.warning("Please paste some maintenance requests first.")
        else:
            with st.spinner("Triaging requests by urgency..."):
                result = triage_requests(requests_text)
                st.session_state.servicing_result = result

    if st.session_state.servicing_result:
        _render_servicing_output(st.session_state.servicing_result)
        _render_feedback_section("servicing")


def _render_servicing_output(response: dict):
    if not response.get("success"):
        st.error(f"Triage failed: {response.get('error', 'Unknown error')}")
        return

    r = response["result"]
    queue = r.get("triage_queue", [])
    summary = r.get("summary", {})

    # Summary counts
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Requests", summary.get("total", len(queue)))
    col2.metric("P1 Emergency", summary.get("p1_count", 0))
    col3.metric("P2 Urgent", summary.get("p2_count", 0))
    col4.metric("P3 Routine", summary.get("p3_count", 0))

    st.markdown("---")
    st.markdown("#### Triage Queue")

    for item in queue:
        urgency = item.get("urgency", "P3")
        badge = {"P1": "badge-p1", "P2": "badge-p2", "P3": "badge-p3"}.get(urgency, "badge-p3")
        liability = item.get("liability_flag", False)

        with st.expander(
            f"[{urgency}] Suite {item.get('suite', '—')} — {item.get('description', '')[:80]}",
            expanded=(urgency == "P1"),
        ):
            cols = st.columns([1, 1, 1])
            with cols[0]:
                st.markdown(
                    f"<span class='{badge}'>{item.get('urgency_label', urgency)}</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Vendor:** {item.get('vendor_type', '—')}")
                st.markdown(f"**SLA:** {item.get('response_sla', '—')}")
            with cols[1]:
                if liability:
                    st.markdown(
                        "<span style='color:#991b1b; font-weight:600;'>⚠ Liability Flag</span>",
                        unsafe_allow_html=True,
                    )
                    st.caption(item.get("liability_note", ""))
            with cols[2]:
                st.markdown("**Tenant Message:**")
                st.info(item.get("tenant_message", ""))


# ── BROKER AGENT UI ──────────────────────────────────────────────────────────
def render_broker():
    if st.button("← Back", key="back_broker"):
        st.session_state.active_persona = None
        st.session_state.broker_result = None
        st.rerun()

    st.markdown("## 📊 Broker")
    st.markdown(
        "Enter a market query to get a live research briefing with vacancy, "
        "rents, cap rates, key trends, and the questions your client will ask."
    )

    query = st.text_input(
        "Market query",
        placeholder='e.g. "Austin TX office market Q1 2026"',
        label_visibility="collapsed",
        key="broker_input",
    )

    if st.button("Research Market", key="run_broker", type="primary"):
        if not query.strip():
            st.warning("Please enter a market query first.")
        else:
            with st.spinner("Searching live data and synthesizing market briefing..."):
                result = research_market(query)
                st.session_state.broker_result = result

    if st.session_state.broker_result:
        _render_broker_output(st.session_state.broker_result)
        _render_feedback_section("broker")


def _render_broker_output(response: dict):
    if not response.get("success"):
        st.error(f"Research failed: {response.get('error', 'Unknown error')}")
        return

    r = response["result"]
    snapshot = r.get("market_snapshot", {})

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Vacancy Rate", snapshot.get("vacancy_rate", "—"))
    col2.metric("Avg Asking Rent", snapshot.get("avg_asking_rent", "—"))
    col3.metric("Net Absorption", snapshot.get("net_absorption", "—"))
    col4.metric("Cap Rate Range", snapshot.get("cap_rate_range", "—"))

    st.markdown("---")
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### Key Trends")
        for t in r.get("key_trends", []):
            st.markdown(f"- {t}")

        st.markdown("#### Opportunity Areas")
        for o in r.get("opportunity_areas", []):
            st.markdown(f"- {o}")

    with col_right:
        st.markdown("#### Risk Signals")
        for risk in r.get("risk_signals", []):
            st.markdown(f"- {risk}")

        st.markdown("#### Questions Your Client Will Ask")
        for q in r.get("client_questions", []):
            st.markdown(f"- _{q}_")


# ── FEEDBACK SECTION ─────────────────────────────────────────────────────────
def _render_feedback_section(persona: str):
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    with st.expander("Help us improve — something missing or incorrect?"):
        st.markdown(
            "If this agent couldn't answer your question or returned something unexpected, "
            "let us know. Your feedback goes directly to the product backlog."
        )
        feedback_text = st.text_area(
            "What happened? What were you expecting?",
            key=f"feedback_text_{persona}",
            height=100,
        )
        if st.button("Submit Feedback", key=f"feedback_submit_{persona}"):
            if feedback_text.strip():
                with st.spinner("Classifying and saving feedback..."):
                    result = classify_feedback(feedback_text)
                if result.get("success"):
                    entry = result["result"]
                    st.success(
                        f"Saved as **{entry['priority']} {entry['type']}** — \"{entry['summary']}\""
                    )
                else:
                    st.error(f"Could not save feedback: {result.get('error')}")
            else:
                st.warning("Please describe the issue first.")


# ── ROUTER ───────────────────────────────────────────────────────────────────
persona = st.session_state.get("active_persona")

if persona == "leasing":
    render_leasing()
elif persona == "servicing":
    render_servicing()
elif persona == "broker":
    render_broker()
else:
    render_landing()
