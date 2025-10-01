import asyncio
import logging
from .base import AgentBase
from ..utils.guardrails import extract_ids

log = logging.getLogger("backend.agents.member")


class MemberAgent(AgentBase):
    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        ids = extract_ids(message)
        member_id = ids.get("member_id") or self.recall(session_id, "last_member_id")
        log.info(
            "MemberAgent invoked session_id=%s detected_ids=%s message_preview=%s",
            session_id,
            ids,
            (message[:80] + "...") if len(message) > 80 else message,
        )
        if not member_id:
            log.info("MemberAgent session_id=%s no member_id detected", session_id)
            return "Please provide a Member ID like M1000."
        self.remember(session_id, "last_member_id", member_id)
        m = self.mcp.call("get_member", member_id=member_id)
        if not m:
            log.info("MemberAgent session_id=%s member_id=%s not found", session_id, member_id)
            return f"No member found for {member_id}."
        res = await asyncio.gather(
            self.bus.ask("BenefitsAgent", session_id, "benefits", member_id=member_id),
            self.bus.ask("ClaimsAgent", session_id, "claims", member_id=member_id),
            self.bus.ask("ClinicalAgent", session_id, "notes", member_id=member_id),
        )
        result = f"Member {member_id}: {m['first_name']} {m['last_name']}\n" + "\n".join(f"- {r}" for r in res)
        log.info("MemberAgent session_id=%s member_id=%s result=%s", session_id, member_id, result)
        return result
