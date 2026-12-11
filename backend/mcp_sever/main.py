import os
from pathlib import Path

from mcp.server import MCPServer

from backend.common.config.bootstrap import load_batch_config
from backend.mcp_sever.runtime import register_tool

if __name__ == "__main__":
    main_path = Path(__file__).resolve().parents[1]

    different = os.environ.get("APP_ENV")
    env_dir = str(main_path / "env" / different)
    config_dir = str(main_path / "config")

    batch_config = load_batch_config(
        env_dir=env_dir,
        config_dir=config_dir,
    )
    mcp = MCPServer("predictive_medicine")
    register_tool(mcp)
    mcp.run(transport="stdio")