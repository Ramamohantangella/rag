"""Launch the workspace MCP server with the repository as its working directory."""

import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.chdir(PROJECT_ROOT)
sys.path.insert(0, str(PROJECT_ROOT))

from app.mcp_server import main  # noqa: E402


if __name__ == "__main__":
    main()
