import os, json, logging, time, asyncio
from typing import AsyncGenerator, Dict, Any, List
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI
from .utils.logging_config import setup_logging
from .utils.sse import sse_response, format_sse
from .utils.guardrails import block_sensitive, extract_ids
from .db.connection import get_conn
from .db.init_db import init_db
from .db.ingest_synthetic import run_all
from .mcp.client import MCPClient
from .agents.router import A2ABus
from .agents.member_agent import MemberAgent
from .agents.claims_agent import ClaimsAgent
from .agents.provider_agent import ProviderAgent
from .agents.benefits_agent import BenefitsAgent
from .agents.clinical_agent import ClinicalAgent
from .router.lc_router import build_router
from .observability.metrics import METRICS, Timer

setup_logging(); log = logging.getLogger("backend"); log.info("Backend logging configured at INFO level")
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY"); OPENAI_MODEL = os.getenv("OPENAI_MODEL","gpt-5-nano")
CACHE_TTL = int(os.getenv("CACHE_TTL_SECONDS","3600"))

app = FastAPI(title="Healthcare Assistant — Unified (1–5 + CSV + Metrics UI)")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def _startup():
    log.info("Startup event triggered")
    init_db()
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) AS n FROM members").fetchone()["n"]
    conn.close()
    if n == 0:
        log.info("No member records found; seeding synthetic data")
        run_all()
        log.info("Seeded CSV data.")
    else:
        log.info("Database already seeded with %s members", n)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    METRICS.inc("http_requests_total")
    log.info("HTTP request start method=%s path=%s", request.method, request.url.path)
    with Timer(f"http_{request.url.path}"):
        response = await call_next(request)
    log.info(
        "HTTP request complete method=%s path=%s status=%s",
        request.method,
        request.url.path,
        getattr(response, "status_code", "unknown"),
    )
    return response

class LoginRequest(BaseModel): username: str; password: str
@app.post("/auth/login")
def login(p: LoginRequest):
    log.info("Login attempt username=%s", p.username)
    if p.username=="admin" and p.password=="admin":
        log.info("Login success username=%s", p.username)
        return {"token":"dev-admin-token"}
    log.warning("Login failed username=%s", p.username)
    raise HTTPException(status_code=401, detail="Invalid credentials")

class CreateSessionRequest(BaseModel): title: str | None = None
@app.post("/sessions")
def create_session(p: CreateSessionRequest):
    import uuid
    sid = str(uuid.uuid4())
    conn = get_conn()
    title = p.title or "New Chat"
    conn.execute("INSERT INTO chat_sessions (session_id, title) VALUES (?,?)",(sid, title))
    conn.commit()
    conn.close()
    log.info("Created chat session session_id=%s title=%s", sid, title)
    return {"session_id": sid}

@app.get("/sessions")
def sessions():
    conn = get_conn()
    rows = conn.execute("SELECT session_id, title, created_at FROM chat_sessions ORDER BY created_at DESC").fetchall()
    conn.close()
    log.info("Fetched sessions count=%s", len(rows))
    return {"sessions":[dict(r) for r in rows]}

@app.get("/sessions/{session_id}/messages")
def messages(session_id: str):
    conn = get_conn()
    rows = conn.execute("SELECT role, content, created_at FROM chat_messages WHERE session_id=? ORDER BY id ASC",(session_id,)).fetchall()
    conn.close()
    log.info("Fetched messages session_id=%s count=%s", session_id, len(rows))
    return {"messages":[dict(r) for r in rows]}

# Agents & router
mcp = MCPClient(); bus = A2ABus()
bus.register("MemberAgent", MemberAgent("MemberAgent", mcp, bus))
bus.register("ClaimsAgent", ClaimsAgent("ClaimsAgent", mcp, bus))
bus.register("ProviderAgent", ProviderAgent("ProviderAgent", mcp, bus))
bus.register("BenefitsAgent", BenefitsAgent("BenefitsAgent", mcp, bus))
bus.register("ClinicalAgent", ClinicalAgent("ClinicalAgent", mcp, bus))
router = build_router()

def _client(): return OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# Function tools
def tools() -> List[Dict[str, Any]]:
    return [
        {"type":"function","function":{"name":"get_member","description":"Fetch member by ID","parameters":{"type":"object","properties":{"member_id":{"type":"string"}},"required":["member_id"]}}},
        {"type":"function","function":{"name":"get_benefits","description":"Fetch benefits for member","parameters":{"type":"object","properties":{"member_id":{"type":"string"}},"required":["member_id"]}}},
        {"type":"function","function":{"name":"get_claim","description":"Fetch claim by ID","parameters":{"type":"object","properties":{"claim_id":{"type":"string"}},"required":["claim_id"]}}},
        {"type":"function","function":{"name":"get_provider","description":"Fetch provider by ID","parameters":{"type":"object","properties":{"provider_id":{"type":"string"}},"required":["provider_id"]}}},
        {"type":"function","function":{"name":"get_member_claims_summary","description":"Summarize recent claims","parameters":{"type":"object","properties":{"member_id":{"type":"string"}},"required":["member_id"]}}},
        {"type":"function","function":{"name":"get_member_notes_summary","description":"Summarize recent clinical notes","parameters":{"type":"object","properties":{"member_id":{"type":"string"}},"required":["member_id"]}}},
    ]

# Simple SQLite-backed cache
def _cache_key(name: str, args: Dict[str, Any]) -> str:
    return json.dumps({"name": name, "args": args}, sort_keys=True)
def cache_get(name: str, args: Dict[str, Any]) -> str | None:
    conn=get_conn()
    row = conn.execute("SELECT result_json, created_at FROM tool_cache WHERE tool_name=? AND args_json=?", (name, _cache_key(name,args))).fetchone()
    conn.close()
    if not row: return None
    if int(time.time()) - int(row["created_at"]) > CACHE_TTL: return None
    return row["result_json"]
def cache_set(name: str, args: Dict[str, Any], result_json: str):
    conn=get_conn()
    conn.execute("INSERT OR REPLACE INTO tool_cache (tool_name, args_json, result_json, created_at) VALUES (?,?,?,?)",
                 (name, _cache_key(name,args), result_json, int(time.time())))
    conn.commit(); conn.close()

async def exec_tool(name: str, args: Dict[str, Any]) -> str:
    cached = cache_get(name, args)
    if cached is not None:
        METRICS.inc(f"tool_cache_hit_{name}")
        log.info("Tool cache hit name=%s args=%s", name, args)
        return cached
    METRICS.inc(f"tool_call_{name}")
    log.info("Executing tool name=%s args=%s", name, args)
    if name == "get_member": res = json.dumps(mcp.call("get_member", **args) or {})
    elif name == "get_benefits": res = json.dumps(mcp.call("get_benefits", **args) or [])
    elif name == "get_claim": res = json.dumps(mcp.call("get_claim", **args) or {})
    elif name == "get_provider": res = json.dumps(mcp.call("get_provider", **args) or {})
    elif name == "get_member_claims_summary":
        txt = await bus.ask("ClaimsAgent", args.get("member_id"), "recent claims", member_id=args.get("member_id"))
        res = json.dumps({"summary": txt})
    elif name == "get_member_notes_summary":
        txt = await bus.ask("ClinicalAgent", args.get("member_id"), "recent notes", member_id=args.get("member_id"))
        res = json.dumps({"summary": txt})
    else: res = "{}"
    cache_set(name, args, res)
    log.info("Tool execution complete name=%s args=%s result_preview=%s", name, args, (res[:120] + "...") if len(res) > 120 else res)
    return res

def _bump_tokens(resp):
    # Extract token usage from OpenAI responses and add to metrics counters
    try:
        usage = getattr(resp, "usage", None)
        if not usage and hasattr(resp, "choices"):
            # Some SDK variants attach usage at top-level; already covered
            pass
        if usage:
            # support both prompt/completion and input/output names
            p = getattr(usage, "prompt_tokens", None) or getattr(usage, "input_tokens", None) or 0
            c = getattr(usage, "completion_tokens", None) or getattr(usage, "output_tokens", None) or 0
            try:
                # In case dict-like
                if isinstance(usage, dict):
                    p = usage.get("prompt_tokens") or usage.get("input_tokens") or 0
                    c = usage.get("completion_tokens") or usage.get("output_tokens") or 0
            except Exception: pass
            METRICS.inc("tokens_input_total", int(p or 0))
            METRICS.inc("tokens_output_total", int(c or 0))
            log.info("Token usage prompt=%s completion=%s", p, c)
    except Exception:
        pass

async def model_loop(user_q: str, session_id: str, route: str | None) -> str:
    log.info(
        "Model loop start session_id=%s route=%s question_preview=%s",
        session_id,
        route,
        (user_q[:120] + "...") if len(user_q) > 120 else user_q,
    )
    ids = extract_ids(user_q)
    log.info("Model loop session_id=%s extracted_ids=%s", session_id, ids)
    if route == "claims": pre = await bus.ask("ClaimsAgent", session_id, user_q, member_id=ids.get("member_id"))
    elif route == "benefits": pre = await bus.ask("BenefitsAgent", session_id, user_q, member_id=ids.get("member_id"))
    elif route == "clinical": pre = await bus.ask("ClinicalAgent", session_id, user_q, member_id=ids.get("member_id"))
    elif route == "provider": pre = await bus.ask("ProviderAgent", session_id, user_q, provider_id=ids.get("provider_id"))
    else: pre = await bus.ask("MemberAgent", session_id, user_q)
    log.info("Model loop session_id=%s pre_context_preview=%s", session_id, (pre[:120] + "...") if len(pre) > 120 else pre)

    client = _client()
    if not client:
        log.warning("Model loop session_id=%s OpenAI client unavailable, returning pre-context", session_id)
        return pre
    msgs = [
        {"role":"system","content":"You are a healthcare assistant. Use function tools to check facts before answering. Avoid sensitive identifiers."},
        {"role":"user","content": f"{user_q}\n\nContext:\n{pre}"}
    ]
    t = tools()
    for _ in range(6):
        resp = client.chat.completions.create(model=OPENAI_MODEL, messages=msgs, tools=t, tool_choice="auto")
        _bump_tokens(resp)
        m = resp.choices[0].message
        if getattr(m, "tool_calls", None):
            log.info("Model loop session_id=%s tool_calls=%s", session_id, [tc.function.name for tc in m.tool_calls])
            msgs.append({"role":"assistant","content": m.content or "", "tool_calls": [tc.dict() for tc in m.tool_calls]})
            for tc in m.tool_calls:
                import json as _json
                try: a = _json.loads(tc.function.arguments or "{}")
                except Exception: a = {}
                log.info("Model loop session_id=%s executing tool_call name=%s args=%s", session_id, tc.function.name, a)
                out = await exec_tool(tc.function.name, a)
                msgs.append({"role":"tool","tool_call_id": tc.id, "content": out})
            continue
        result = (m.content or "").strip()
        log.info("Model loop session_id=%s final_response=%s", session_id, (result[:200] + "...") if len(result) > 200 else result)
        return result
    log.warning("Model loop session_id=%s exhausted tool iterations", session_id)
    return "I couldn't complete the request with the available tools."

class ChatRequest(BaseModel): session_id: str; message: str

async def _stream(session_id: str, message: str) -> AsyncGenerator[str,None]:
    log.info(
        "Stream start session_id=%s message_preview=%s",
        session_id,
        (message[:120] + "...") if len(message) > 120 else message,
    )
    guard = block_sensitive(message)
    if guard:
        log.info("Guardrail response session_id=%s message=%s", session_id, guard)
        yield format_sse(guard)
        return
    conn=get_conn(); conn.execute("INSERT INTO chat_messages (session_id, role, content) VALUES (?,?,?)",(session_id,"user",message)); conn.commit(); conn.close()
    log.info("Stored user message session_id=%s", session_id)
    route = router.invoke({"message": message}).get("route")
    log.info("Routing decision session_id=%s route=%s", session_id, route)
    with Timer("chat_answer_time"):
        final = await model_loop(message, session_id, route)
    conn=get_conn(); conn.execute("INSERT INTO chat_messages (session_id, role, content) VALUES (?,?,?)",(session_id,"assistant",final)); conn.commit(); conn.close()
    log.info(
        "Stored assistant message session_id=%s final_length=%s",
        session_id,
        len(final),
    )
    for i in range(0, len(final), 60):
        yield format_sse(final[i:i+60])
        await asyncio.sleep(0.005)
    log.info("Completed stream session_id=%s", session_id)

@app.post("/chat/sse")
async def chat_sse(req: ChatRequest):
    log.info("Received chat SSE POST session_id=%s", req.session_id)
    async def gen():
        async for evt in _stream(req.session_id, req.message): yield evt
    return sse_response(gen())

@app.get("/chat/sse")
async def chat_sse_get(session_id: str = Query(...), message: str = Query(...)):
    log.info("Received chat SSE GET session_id=%s", session_id)
    async def gen():
        async for evt in _stream(session_id, message): yield evt
    return sse_response(gen())

@app.get("/health")
def health():
    log.info("Health check ping")
    return {"status":"ok"}

@app.get("/metrics")
def metrics():
    snapshot = METRICS.snapshot()
    log.info("Metrics snapshot served keys=%s", list(snapshot.keys()))
    return snapshot
