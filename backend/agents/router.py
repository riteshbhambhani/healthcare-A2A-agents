import logging

log = logging.getLogger("backend.agents.bus")


class A2ABus:
    def __init__(self):
        self.agents = {}

    def register(self, name: str, agent):
        self.agents[name] = agent
        log.info("Registered agent name=%s", name)

    async def ask(self, agent_name: str, session_id: str, message: str, **kwargs) -> str:
        agent = self.agents.get(agent_name)
        if not agent:
            log.warning("Agent lookup failed name=%s session_id=%s", agent_name, session_id)
            return f"Agent '{agent_name}' not found."
        log.info("Dispatching to agent=%s session_id=%s message_preview=%s kwargs=%s", agent_name, session_id, (message[:80] + "...") if len(message) > 80 else message, kwargs)
        response = await agent.handle(session_id, message, **kwargs)
        preview = (response[:120] + "...") if len(response) > 120 else response
        log.info("Agent=%s session_id=%s responded=%s", agent_name, session_id, preview)
        return response
