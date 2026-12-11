from mcp.server import MCPServer

from backend.mcp_sever.checkup.runtime import register_checkup_tool


def register_tool(mcp: MCPServer) -> None:
    register_checkup_tool(mcp)