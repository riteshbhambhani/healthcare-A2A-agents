# Minimal FastMCP-like client wrapper around our local MCPServer
import logging
from .server import MCPServer

log = logging.getLogger("backend.mcp.client")


class MCPClient:
    def __init__(self):
        self.server = MCPServer()
        tools = [name for name in dir(self.server) if not name.startswith("_") and callable(getattr(self.server, name))]
        log.info("Initialized MCP client with available tools: %s", tools)

    def call(self, tool: str, **kwargs):
        fn = getattr(self.server, tool, None)
        if not fn:
            log.error("Attempted to call unknown MCP tool '%s'", tool)
            raise ValueError(f"Unknown MCP tool: {tool}")
        log.info("Calling MCP tool '%s' with params=%s", tool, kwargs)
        result = fn(**kwargs)
        size = len(result) if hasattr(result, "__len__") else "n/a"
        log.info("MCP tool '%s' returned type=%s size=%s", tool, type(result).__name__, size)
        return result
