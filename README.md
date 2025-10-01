Healthcare Call Center Agent 

An AI-powered healthcare call center assistant built with FastAPI, LangChain, SQLite, and React, designed to run locally (Mac Air M4, 24 GB RAM) but scalable to production.

The assistant can handle member inquiries about benefits, claims, providers, and clinical notes using agent-to-agent (A2A) orchestration and FHIR-inspired synthetic data.
It comes with a chat UI, session memory, metrics dashboard, and CSV-based data ingestion.

Description

This project simulates a healthcare call center agent:

5 domain-specific agents (Member, Claims, Benefits, Clinical Notes, Provider) communicating via A2A bus.

Member agent as orchestrator: routes queries and aggregates results.

Session-based memory persisted in SQLite.

Synthetic FHIR-compliant CSV data (20 records per table) seeded at startup.

Metrics collection: requests, tool calls, cache hits, latency, and LLM token usage.

Frontend UI similar to ChatGPT with SSE streaming and live metrics dashboard.

Tech Stack

Backend

FastAPI
 — API + SSE streaming

LangChain
 — routing & orchestration

SQLite
 — lightweight DB for structured data, memory, sessions, metrics cache

[FastMCP (custom lightweight)** — exposes DB tools (get_member, get_claim, etc.)

[OpenAI GPT-5 nano (via API)] — LLM inference

Frontend

React
 + Vite
 — Chat UI + Metrics dashboard

SSE (Server-Sent Events) — live streaming responses

Admin login (admin/admin)

Data

Synthetic FHIR-based CSVs: members, providers, benefits, claims, clinical_notes, plus reference icd_codes, cpt_codes, benefit_categories.

Setting up Instructions
Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set OPENAI_API_KEY; keep OPENAI_MODEL=gpt-5-nano
uvicorn backend.app:app --reload --port 8000

Frontend
cd frontend
npm install
npm run dev
# open http://localhost:5173  (login: admin/admin)

DB reseeding (from CSV)
python backend/scripts/reseed_from_csv.py

📂 Folder Structure
healthcare-callcenter-agent/
├── backend/
│   ├── app.py                 # FastAPI entrypoint
│   ├── agents/                # Member, Claims, Benefits, Clinical, Provider agents
│   ├── db/
│   │   ├── schema.sql         # Normalized schema (tabular, FHIR-style)
│   │   ├── app.db             # SQLite DB
│   │   ├── ingest_synthetic.py# CSV ingestion pipeline
│   │   └── init_db.py         # Schema init
│   ├── data/                  # CSV datasets (20 rows each)
│   ├── utils/                 # Logging, guardrails, SSE helpers
│   ├── router/                # LangChain router
│   ├── mcp/                   # FastMCP-style server/client
│   ├── observability/         # Metrics collection
│   ├── logs/                  # app.log
│   └── scripts/               # reseed_from_csv.py
├── frontend/
│   ├── src/components/        # Chat, Metrics UI
│   ├── src/pages/             # Login, App shell
│   └── vite.config.js         # Vite setup
└── README.md

Data Generation

20 records per table, seeded from backend/data/.

FHIR-inspired structure:

Members → Benefits → Claims → Clinical Notes

Providers linked to both claims & notes

Stored tabularly (not as JSON blobs).

Seeded at startup if DB empty.

Memory Utilization

Per-session memory stored in session_memory table.

Agents store/retrieve last-used IDs (member_id, claim_id, etc.).

Ensures continuity across a session (like “Show me benefits for the same member”).

Metrics & Observability
Backend

/metrics JSON endpoint
Returns:

http_requests_total

tool_call_*, tool_cache_hit_*

tokens_input_total, tokens_output_total

Timers with count and avg_ms per operation

Frontend Metrics Dashboard

Live auto-refresh (2s)

Displays:

HTTP requests

Tool calls & cache hits

Token usage (input → output)

Timer averages (latency breakdowns)

Example Queries

“Show details for member M1000”

“Benefits for member M1003”

“Summarize recent claims for member M1005”

“Any recent clinical notes for member M1004?”

“Provider P2002 details”

Future Improvements

Add per-session token usage stats

Time-series graphs for metrics (sparklines)

Expand CSV to 100+ records with realistic coding (ICD/CPT)