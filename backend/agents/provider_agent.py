import logging
from .base import AgentBase

log = logging.getLogger("backend.agents.provider")


class ProviderAgent(AgentBase):
    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        provider_id = kwargs.get("provider_id")
        log.info("ProviderAgent invoked session_id=%s provider_id=%s message_preview=%s", session_id, provider_id, (message[:80] + "...") if len(message) > 80 else message)
        if not provider_id:
            log.info("ProviderAgent session_id=%s missing provider_id", session_id)
            return "Provide provider_id."
        p = self.mcp.call("get_provider", provider_id=provider_id)
        if not p:
            log.info("ProviderAgent session_id=%s provider_id=%s not found", session_id, provider_id)
            return f"No provider {provider_id}"
        result = f"Provider {provider_id}: {p.get('first_name','')} {p.get('last_name','')} ({p.get('specialty','')})"
        log.info("ProviderAgent session_id=%s provider_id=%s result=%s", session_id, provider_id, result)
        return result
