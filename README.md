Healthcare Call Center Agent

An AI-powered healthcare call center assistant built with FastAPI, LangChain, SQLite, and React. The application simulates a call center workflow where members can inquire about benefits, claims, providers, and clinical notes. It uses agent-to-agent (A2A) orchestration with the Member agent acting as the orchestrator. All data is seeded from FHIR-inspired CSV files.

Description

This project demonstrates a modular healthcare assistant system with the following features:

Five domain-specific agents (Member, Claims, Benefits, Clinical Notes, Provider) communicating over an A2A bus.

The Member agent acts as the orchestrator, routing queries to other agents.

Session-based memory persisted in SQLite for continuity across chats.

Synthetic tabular data generated in CSV format and loaded at startup.

Metrics collection including HTTP requests, tool calls, cache hits, latency, and LLM token usage.

Frontend chat interface similar to ChatGPT with SSE streaming and a metrics dashboard.

Tech Stack

Backend

FastAPI for API and SSE endpoints

LangChain for intent routing and orchestration

SQLite for structured data, sessions, and memory

Lightweight FastMCP-style server for DB tool access

OpenAI GPT-5 nano (via API) for LLM inference

Frontend

React with Vite for UI

SSE for live streaming responses

Data

CSV files (20 records per table) representing members, providers, benefits, claims, and clinical notes

Additional reference CSVs for ICD codes, CPT codes, and benefit categories

Setting up Instructions
Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set your OPENAI_API_KEY, keep OPENAI_MODEL=gpt-5-nano
uvicorn backend.app:app --reload --port 8000

Frontend
cd frontend
npm install
npm run dev
# open http://localhost:5173  (login with admin/admin)

Reseeding the Database

To reset and re-seed the database from CSV:

python backend/scripts/reseed_from_csv.py

Folder Structure
healthcare-callcenter-agent/
├── backend/
│   ├── app.py                 # FastAPI entrypoint
│   ├── agents/                # Member, Claims, Benefits, Clinical, Provider agents
│   ├── db/
│   │   ├── schema.sql         # Normalized schema
│   │   ├── app.db             # SQLite DB file
│   │   ├── ingest_synthetic.py# CSV ingestion pipeline
│   │   └── init_db.py         # Schema initialization
│   ├── data/                  # CSV datasets (20 records each)
│   ├── utils/                 # Logging, guardrails, SSE helpers
│   ├── router/                # LangChain router
│   ├── mcp/                   # FastMCP server/client
│   ├── observability/         # Metrics collection
│   ├── logs/                  # app.log
│   └── scripts/               # reseed_from_csv.py
├── frontend/
│   ├── src/components/        # Chat and Metrics UI
│   ├── src/pages/             # Login, App shell
│   └── vite.config.js         # Vite configuration
└── README.md

Data Generation

All data is stored as CSV in backend/data/

20 rows each for members, providers, benefits, claims, and clinical notes

Reference CSVs: ICD codes, CPT codes, benefit categories

Data is loaded into normalized SQLite tables at startup

Data relationships are maintained: members linked to benefits, claims, and notes, with providers referenced accordingly

Memory Utilization

Each chat session has memory stored in the session_memory table

Agents use memory to recall context such as the last member ID

This enables multi-turn conversations without repeating identifiers

Metrics Page

Backend exposes /metrics endpoint with:

HTTP request counts

Tool calls and cache hits

Token usage (input and output totals)

Timer statistics (counts and average latency)

Frontend Metrics dashboard auto-refreshes and displays:

HTTP requests

Tool calls

Cache hits

Token usage (input → output)

Timer breakdowns

Example Queries

Show details for member M1000

Benefits for member M1003

Summarize recent claims for member M1005

Any recent clinical notes for member M1004

Provider P2002 details
