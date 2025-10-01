import logging
from ..db.connection import get_conn
from .base import AgentBase

log = logging.getLogger("backend.agents.claims")


class ClaimsAgent(AgentBase):
    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        member_id = kwargs.get("member_id")
        claim_id = kwargs.get("claim_id")
        log.info(
            "ClaimsAgent invoked session_id=%s member_id=%s claim_id=%s message_preview=%s",
            session_id,
            member_id,
            claim_id,
            (message[:80] + "...") if len(message) > 80 else message,
        )
        if claim_id:
            c = self.mcp.call("get_claim", claim_id=claim_id)
            if c:
                result = f"Claim {claim_id} on {c['service_date']} status {c['status']}; member OOP ${c['member_responsibility']}"
                log.info("ClaimsAgent session_id=%s claim_id=%s result=%s", session_id, claim_id, result)
                return result
            log.info("ClaimsAgent session_id=%s claim_id=%s not found", session_id, claim_id)
            return f"No claim {claim_id}"
        if member_id:
            conn = get_conn()
            rows = conn.execute(
                "SELECT claim_id, service_date, status, member_responsibility FROM claims WHERE member_id=? ORDER BY service_date DESC LIMIT 3",
                (member_id,),
            ).fetchall()
            conn.close()
            if not rows:
                log.info("ClaimsAgent session_id=%s member_id=%s no recent claims", session_id, member_id)
                return f"No claims for {member_id}"
            result = "Claims: " + "; ".join(
                f"{r['claim_id']} ({r['service_date']} {r['status']}; ${r['member_responsibility']})" for r in rows
            )
            log.info("ClaimsAgent session_id=%s member_id=%s result=%s", session_id, member_id, result)
            return result
        log.info("ClaimsAgent session_id=%s missing identifiers", session_id)
        return "Provide claim_id or member_id."
