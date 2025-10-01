import logging
from typing import Dict, Any
from langchain_core.runnables import RunnableLambda

log = logging.getLogger("backend.router")


def build_router():
    def detect(inp: Dict[str, Any]):
        msg = (inp.get("message") or "").lower()
        if "claim" in msg:
            route = "claims"
        elif "benefit" in msg:
            route = "benefits"
        elif "note" in msg or "clinical" in msg:
            route = "clinical"
        elif "provider" in msg or "doctor" in msg:
            route = "provider"
        else:
            route = "member"
        log.info(
            "Router selected route=%s for message_preview=%s",
            route,
            (msg[:80] + "...") if len(msg) > 80 else msg,
        )
        return {"route": route}

    return RunnableLambda(detect)
