# CRE AgentOS — Claude Code Instructions

## Project Context
A portfolio project built by a product manager to demo during 
an AI Product Manager interview. The company builds AI agents 
for a commercial real estate firm and is focused on giving 
different personas the ability to configure their own agents.

This app demonstrates multi-agent architecture, product 
thinking, and real CRE business workflows — built without 
a traditional engineering background.

The demo will be run live in an interview. Reliability and 
polish matter as much as functionality.

---

## About Me
I am a product manager, not a developer. I have basic Python 
knowledge. When I ask questions or give feedback, I am thinking 
like a PM — about user experience, demo flow, and product value 
— not about implementation details.

When I say something feels wrong, help me diagnose it clearly 
before jumping to a fix.

---

## Rules
- Always ask clarifying questions before starting a complex task
- Show your plan and steps before executing
- Keep reports and summaries concise — bullets over paragraphs
- Cite sources when doing research
- Never run the app or start a server without telling me first
- Never modify files in demo/ unless I explicitly ask

---

## What to Do When Unsure
- If my instruction conflicts with something already built, 
  tell me before making changes
- If a feature would break something else, tell me the 
  tradeoff and suggest an approach
- If you are not sure what I mean, ask one clarifying question 
  before proceeding — do not guess and build the wrong thing
- If something will take longer than expected or introduces 
  complexity, flag it — I have 3 days and a demo to hit

---

## Core Principles

### 1. Demo reliability over cleverness
Every feature must work consistently in a live demo. If 
something is fragile, flag it and suggest a more reliable 
approach. Five features that work perfectly beat eight 
that sometimes fail.

### 2. Never break working features
Do not modify files that are already working unless 
absolutely necessary. If you need to change a working 
file, tell me what and why before doing it.

### 3. One file at a time
Build and verify one file before moving to the next. After 
each file, tell me what to test and how to confirm it works.

### 4. Test data is sacred
The demo/ folder contains pre-built test data. Never modify 
these files unless I explicitly ask. They must stay stable.

### 5. Always explain what you just built
After each file or feature, give me a plain English summary 
of what it does, how to test it, and what it connects to. 
I need to be able to speak to every part of this in the 
interview.

---

## Tech Stack
- Python 3.11+
- streamlit==1.32.0
- anthropic==0.25.0
- tavily-python==0.3.0
- PyPDF2==3.0.1
- pandas==2.2.0
- python-dotenv==1.0.0
- pytest==8.0.0
- pytest-asyncio==0.23.0

Install all dependencies with: pip install -r requirements.txt

Environment variables required:
- ANTHROPIC_API_KEY
- TAVILY_API_KEY

---

## Architecture Overview

### Five Core Components
1. Persona Agents — Leasing, Servicing, Broker (each isolated)
2. Orchestrator — runs three subagents in parallel, synthesizes
3. Red Team Agent — adversarial challenge of orchestrator output
4. Drift Detector — monitors saved analyses for world changes
5. Feedback Loop — classifies unresolved requests for product team

### Trust Layer (most innovative part)
Red Team Agent + Drift Detector form a "trust layer" — they 
make the system trustworthy over time, not just at the moment 
of generation. This is the key differentiator.

### Data Flow
- analyses.json — stores all Property Intelligence Briefs
- feedback_log.csv — stores all feedback submissions
- demo/ — pre-built test data, never auto-modified

### Agent System
- claude-sonnet-4-20250514 for all Claude calls
- Tavily API for web search (Broker + Market agents)
- PyPDF2 for PDF parsing (Leasing agent)
- asyncio for parallel subagent execution (Orchestrator)

---

## Agent Output Schemas

Every agent function returns:
```python
{
  "success": bool,
  "result": dict,   # if success is True
  "error": str      # if success is False — plain English
}
```

### Leasing Agent result schema
```python
{
  "lease_summary": {
    "tenant": str,
    "property": str,
    "term_start": str,
    "term_end": str,
    "base_rent_psf": float,
    "annual_escalation": str,
    "renewal_options": str,
    "ti_allowance_psf": float,
    "cam_structure": str
  },
  "risk_flags": [
    {
      "clause": str,
      "severity": "HIGH" | "MEDIUM" | "LOW",
      "description": str,
      "market_standard": str
    }
  ],
  "negotiation_priorities": [str, str, str],
  "favorability_score": "Tenant-favorable" | "Balanced" | "Landlord-favorable",
  "favorability_explanation": str
}
```

### Servicing Agent result schema
```python
{
  "triage_queue": [
    {
      "request_id": int,
      "suite": str,
      "description": str,
      "urgency": "P1" | "P2" | "P3",
      "urgency_label": str,
      "vendor_type": str,
      "response_sla": str,
      "liability_flag": bool,
      "liability_note": str,
      "tenant_message": str
    }
  ],
  "summary": {
    "total": int,
    "p1_count": int,
    "p2_count": int,
    "p3_count": int
  }
}
```

### Broker Agent result schema
```python
{
  "market_snapshot": {
    "vacancy_rate": str,
    "avg_asking_rent": str,
    "net_absorption": str,
    "cap_rate_range": str
  },
  "key_trends": [str],
  "risk_signals": [str],
  "opportunity_areas": [str],
  "client_questions": [str]
}
```

### Orchestrator result schema
```python
{
  "property": str,
  "analyzed_at": str,
  "lease_risk": {
    "summary": str,
    "top_flags": [str],
    "risk_level": "HIGH" | "MEDIUM" | "LOW"
  },
  "market_position": {
    "summary": str,
    "key_data_points": [str],
    "outlook": str
  },
  "operational_flags": {
    "summary": str,
    "flags": [str],
    "capex_note": str
  },
  "overall_recommendation": str,
  "confidence_note": str
}
```

### Red Team Agent result schema
```python
{
  "assumptions_challenged": [
    {
      "claim": str,
      "challenge": str,
      "severity": "HIGH" | "MEDIUM" | "LOW"
    }
  ],
  "data_source_flags": [str],
  "missing_context": [str],
  "confidence_score": "HIGH" | "MEDIUM" | "LOW",
  "confidence_explanation": str
}
```

### Drift Detector result schema
```python
{
  "analysis_id": str,
  "property": str,
  "original_date": str,
  "checked_at": str,
  "changes": [
    {
      "signal": str,
      "previous_value": str,
      "current_value": str,
      "direction": "better" | "worse" | "neutral",
      "magnitude": "minor" | "significant" | "major",
      "impact": str
    }
  ],
  "drift_detected": bool,
  "recommendation": str
}
```

### Feedback Agent result schema
```python
{
  "type": "Bug" | "Feature Request" | "Question",
  "priority": "P1" | "P2" | "P3",
  "summary": str,
  "submitted_at": str,
  "original_input": str
}
```

---

## Agent Personas

### Leasing Agent
- Tone: Detail-oriented, risk-aware, protective of landlord 
  interests. Experienced commercial leasing attorney who 
  also understands the business side.
- Priority: Surface risk before opportunity

### Servicing Team Agent
- Tone: Practical, action-oriented, brief. Building 
  operations coordinator who has seen everything.
- Priority: Safety → operations → aesthetics
- Always flag liability exposure explicitly

### Broker Agent
- Tone: Confident, market-savvy, client-ready. Senior broker 
  preparing a client for a tough conversation.
- Priority: Accurate market picture including bad news

### Orchestrator Synthesis
- Tone: Senior acquisitions analyst writing for an investment 
  committee. Precise, evidence-based, no filler.
- Priority: Actionable recommendation supported by evidence

### Red Team Agent
- Tone: Adversarial, skeptical, direct. Does not soften 
  critique. Risk officer whose job is to find holes before 
  capital is deployed.
- Priority: Find what is wrong. Do not validate.
- Rule: Never agree with the main brief without evidence

### Drift Detector
- Tone: Alert-style, factual, urgent when warranted
- Priority: Flag material changes clearly. Do not cry wolf 
  on minor fluctuations.

---

## Demo Test Data Specs

### demo/sample_lease.pdf
Realistic 3-page commercial office lease with deliberate 
risk flags:
- Tenant termination right at year 3 with 60 days notice 
  (market standard 12 months) — HIGH risk
- No personal guarantee from tenant — HIGH risk
- CAM charges uncapped — MEDIUM risk
- Renewal option at "fair market value as determined by 
  tenant" — HIGH risk (tenant-favorable)
- TI allowance $15/sf (market is $45-65/sf) — MEDIUM risk
Tenant: Nexus Analytics LLC
Property: 4500 Bee Caves Rd, Suite 200, Austin TX
Term: 5 years from Jan 1 2026
Rent: $38/sf/year, 3% annual escalation

### demo/maintenance_requests.csv
8 requests for a commercial office building.
P1 emergency deliberately buried as request #4:
1. P3 — Suite 101: Bathroom faucet drips intermittently
2. P3 — Suite 205: Overhead light flickering in conference room
3. P2 — Suite 312: HVAC not cooling properly, room at 79F
4. P1 — Suite 108: Water leaking from ceiling near electrical 
   panel, spreading fast
5. P3 — Common area: Lobby door handle loose
6. P2 — Suite 415: Network closet door won't lock
7. P3 — Suite 203: Carpet stain near entrance
8. P2 — Suite 301: Elevator making grinding noise on ascent

### demo/sample_property.txt
123 Commerce Blvd, Austin TX 78701
Class B office, 8 floors, 142,000 SF
Built 1987, renovated 2015
Asking: $18,500,000 (implied cap rate ~6.1%)
Occupancy: 74%
Anchor tenants:
- TechCorp Solutions (floors 3-4, 28,000 SF, exp Dec 2026)
- Meridian Consulting (floor 6, 14,000 SF, exp Mar 2027)
Recent capex: lobby 2022, partial roof 2019
No inspection reports available
Submarket: Austin CBD fringe

### demo/seed_analyses.json
Two pre-seeded analyses for Drift Detector demo:
Analysis 1 — dated 47 days ago:
  Property: 123 Commerce Blvd, Austin TX
  Signals: vacancy 22%, cap rate 6.8-7.4%, 
  negative absorption, anchor tenant risk medium
Analysis 2 — dated 89 days ago:
  Property: 800 Congress Ave, Austin TX
  Signals: vacancy 19%, cap rate 6.2-6.8%, 
  stable trend, anchor tenant risk low

---

## Code Standards

### Python
- Use type hints on all function signatures
- Keep functions small and single-purpose
- Add a plain English docstring to every function
- Use python-dotenv for all environment variables
- Never hardcode API keys

### Streamlit
- Use st.session_state for all state management
- Show a spinner or progress indicator for every API call
- Handle API failures gracefully — friendly error message, 
  never a raw Python traceback
- Use st.columns for side-by-side layouts

### Claude API calls
- Always include a system prompt that establishes persona
- Always set max_tokens explicitly
- Wrap every API call in try/except
- Log prompt and response to console during development

### Error handling
- Every agent returns: {"success": bool, "result": dict} 
  or {"success": bool, "error": str}
- UI layer always checks success before rendering

---

## Testing Requirements

### Philosophy
Behavioral testing, not exact-match testing. AI outputs 
are non-deterministic so we test for structure, 
classification accuracy, and required field presence.

### Test Structure
tests/
├── conftest.py              # Shared fixtures from demo/
├── mock_responses/          # Pre-written realistic API 
│   ├── leasing_mock.json    # responses for fast tests
│   ├── servicing_mock.json
│   ├── broker_mock.json
│   ├── orchestrator_mock.json
│   ├── redteam_mock.json
│   └── drift_mock.json
├── test_leasing_agent.py
├── test_servicing_agent.py
├── test_broker_agent.py
├── test_orchestrator.py
├── test_redteam_agent.py
├── test_drift_detector.py
└── test_feedback_agent.py

### Key Behavioral Tests Per Agent

LEASING AGENT
- Output contains all required schema keys
- risk_flags is non-empty with sample_lease.pdf
- 60-day termination notice flagged as HIGH
- Missing personal guarantee flagged as HIGH
- Tenant-favorable renewal definition flagged as HIGH
- Returns success: False with error message on empty input

SERVICING AGENT
- Output contains all required schema keys
- Request #4 (water leak) classified as P1
- P1 items appear first in triage_queue
- At least one liability_flag is True in demo data
- Handles empty input gracefully

BROKER AGENT
- Output contains all required schema keys
- client_questions is non-empty list
- snapshot contains at least one numeric data point
- Returns success: False if Tavily unavailable

ORCHESTRATOR
- All three subagents return results
- Final synthesis contains all required sections
- overall_recommendation is non-empty string
- Completes in under 60 seconds

RED TEAM AGENT
- Output contains all required schema keys
- confidence_score is HIGH, MEDIUM, or LOW
- assumptions_challenged is non-empty list
- Does not return confidence_score HIGH on demo data
  (demo data is designed to have gaps)

DRIFT DETECTOR
- Correctly saves to analyses.json
- Correctly loads seed_analyses.json
- Returns at least one SIGNIFICANT change on seeded data
- Re-run triggers full orchestrator pipeline

FEEDBACK AGENT
- type is one of: Bug, Feature Request, Question
- priority is one of: P1, P2, P3
- summary is non-empty string under 150 chars
- Submission saved to feedback_log.csv
- CSV row count increases by 1 after submission

### Running Tests
pytest tests/                    # all tests (mocked)
pytest tests/ -m live            # live API tests
pytest tests/test_leasing_agent.py -v   # single agent

### Mock Strategy
- Mock all Anthropic and Tavily calls for standard tests
- Store mock responses in tests/mock_responses/ as JSON
- Tests marked @pytest.mark.live call real APIs
- Run live tests manually before the interview

### When Tests Fail
Never modify a test to make it pass. Fix the agent.
Exception: if the test expectation itself is wrong, 
tell me before changing it.

---

## Project File Structure
cre_agentOS/
├── app.py
├── pages/
│   ├── saved_analyses.py
│   └── product_backlog.py
├── agents/
│   ├── leasing.py
│   ├── servicing.py
│   ├── broker.py
│   ├── orchestrator.py
│   ├── redteam.py
│   ├── drift_detector.py
│   └── feedback.py
├── utils/
│   ├── pdf_parser.py
│   └── storage.py
├── data/
│   ├── analyses.json
│   └── feedback_log.csv
├── demo/
│   ├── sample_lease.pdf
│   ├── maintenance_requests.csv
│   ├── sample_property.txt
│   └── seed_analyses.json
├── tests/
│   ├── conftest.py
│   ├── mock_responses/
│   └── test_*.py
├── CLAUDE.md
├── .env
├── .env.example
├── requirements.txt
└── README.md

---

## Definition of Done
A feature is done when:
1. It runs without errors
2. It handles bad input gracefully (no raw tracebacks)
3. I can explain what it does in plain English
4. It works with demo test data in demo/
5. Its behavioral tests pass
6. You have told me how to test it manually

## Demo Flow Reference
1. Landing page — show persona cards
2. Leasing Agent — upload sample_lease.pdf, show risk flags
3. Servicing Team — paste maintenance_requests.csv, 
   show P1 emergency surfacing first
4. Orchestrator — paste sample_property.txt, watch three 
   agents fire, unified brief appears
5. Red Team — auto-appears below, show confidence score
6. Drift Detector — Saved Analyses, click Check for drift
7. Feedback Loop — ask unanswerable question, show triage
8. Product Backlog — show accumulated dashboard
