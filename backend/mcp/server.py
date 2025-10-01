from typing import Dict, Any, List
import logging
from ..db.connection import get_conn

log = logging.getLogger("backend.mcp.server")


class MCPServer:
    def __init__(self):
        self.conn = get_conn()
        log.info("MCP server initialized with persistent DB connection")

    def get_member(self, member_id: str) -> Dict[str, Any]:
        row = self.conn.execute("SELECT * FROM members WHERE member_id=?", (member_id,)).fetchone()
        log.info("Lookup member_id=%s found=%s", member_id, bool(row))
        return dict(row) if row else {}

    def get_provider(self, provider_id: str) -> Dict[str, Any]:
        row = self.conn.execute("SELECT * FROM providers WHERE provider_id=?", (provider_id,)).fetchone()
        log.info("Lookup provider_id=%s found=%s", provider_id, bool(row))
        return dict(row) if row else {}

    def get_claim(self, claim_id: str) -> Dict[str, Any]:
        row = self.conn.execute("SELECT * FROM claims WHERE claim_id=?", (claim_id,)).fetchone()
        log.info("Lookup claim_id=%s found=%s", claim_id, bool(row))
        return dict(row) if row else {}

    def get_benefits(self, member_id: str) -> List[Dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM benefits WHERE member_id=?", (member_id,)).fetchall()
        log.info("Lookup benefits member_id=%s count=%s", member_id, len(rows))
        return [dict(r) for r in rows]

    def get_clinical_notes(self, member_id: str) -> List[Dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM clinical_notes WHERE member_id=?", (member_id,)).fetchall()
        log.info("Lookup clinical notes member_id=%s count=%s", member_id, len(rows))
        return [dict(r) for r in rows]
