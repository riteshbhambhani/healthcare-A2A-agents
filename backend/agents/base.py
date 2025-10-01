import logging
from ..db.connection import get_conn

log = logging.getLogger("backend.agents.base")


class AgentBase:
    def __init__(self, name: str, mcp, bus):
        self.name = name
        self.mcp = mcp
        self.bus = bus
        log.info("Initialized agent name=%s", name)

    def remember(self, session_id: str, key: str, value: str):
        conn = get_conn()
        conn.execute(
            "INSERT OR REPLACE INTO session_memory (session_id, key, value) VALUES (?,?,?)",
            (session_id, key, value),
        )
        conn.commit()
        conn.close()
        log.info("Memory saved agent=%s session_id=%s key=%s", self.name, session_id, key)

    def recall(self, session_id: str, key: str):
        conn = get_conn()
        row = conn.execute(
            "SELECT value FROM session_memory WHERE session_id=? AND key=?",
            (session_id, key),
        ).fetchone()
        conn.close()
        value = row["value"] if row else None
        log.info("Memory lookup agent=%s session_id=%s key=%s hit=%s", self.name, session_id, key, bool(value))
        return value

    async def handle(self, session_id: str, message: str, **kwargs) -> str:
        raise NotImplementedError
