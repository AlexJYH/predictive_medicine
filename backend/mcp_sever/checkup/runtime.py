from mcp.server import MCPServer
from mcp_types import ToolAnnotations

from backend.mcp_sever.checkup.mcp_tool.checkup_person import get_checkup_person_info


def register_checkup_tool(mcp: MCPServer) -> None:
    tools = (
        get_checkup_person_info,
    )
    for tool in tools:
        mcp.add_tool(
            tool,
            annotations=ToolAnnotations(read_only_hint=True),
            structured_output=True,
        )