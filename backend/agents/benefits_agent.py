import logging
from .base import AgentBase

log = logging.getLogger("backend.agents.benefits")


class BenefitsAgent(AgentBase):
    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        member_id = kwargs.get("member_id")
        log.info("BenefitsAgent invoked session_id=%s member_id=%s message_preview=%s", session_id, member_id, (message[:80] + "...") if len(message) > 80 else message)
        if not member_id:
            log.info("BenefitsAgent missing member_id session_id=%s", session_id)
            return "Provide member_id."
        ben = self.mcp.call("get_benefits", member_id=member_id)
        if not ben:
            log.info("BenefitsAgent no benefits found session_id=%s member_id=%s", session_id, member_id)
            return f"No benefits for {member_id}"
        b = ben[0]
        result = f"Plan {b['plan_name']} (deductible ${b['deductible_amount']}, OOP max ${b['oop_max']})"
        log.info("BenefitsAgent session_id=%s member_id=%s result=%s", session_id, member_id, result)
        return result
