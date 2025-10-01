import logging
from .base import AgentBase

log = logging.getLogger("backend.agents.clinical")


class ClinicalAgent(AgentBase):
    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        member_id = kwargs.get("member_id")
        log.info("ClinicalAgent invoked session_id=%s member_id=%s message_preview=%s", session_id, member_id, (message[:80] + "...") if len(message) > 80 else message)
        if not member_id:
            log.info("ClinicalAgent missing member_id session_id=%s", session_id)
            return "Provide member_id."
        notes = self.mcp.call("get_clinical_notes", member_id=member_id)
        if not notes:
            log.info("ClinicalAgent session_id=%s member_id=%s no notes found", session_id, member_id)
            return f"No clinical notes for {member_id}"
        latest = sorted(notes, key=lambda n: n['note_date'], reverse=True)[0]
        result = f"Latest note {latest['note_id']} ({latest['note_type']} on {latest['note_date']}): {latest['note_title']}"
        log.info("ClinicalAgent session_id=%s member_id=%s result=%s", session_id, member_id, result)
        return result
