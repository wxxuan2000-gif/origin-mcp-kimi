"""Write or update the origin-mcp-kimi MCP server entry in Kimi Code CLI's mcp.json.

Run this from the virtual environment you installed origin-mcp-kimi into::

    .venv\\Scripts\\python.exe scripts\\install_kimi_mcp.py

The script detects the current Python interpreter (``sys.executable``) and
records it as the MCP server command in ``%USERPROFILE%\\.kimi\\mcp.json``.

If an existing server already uses ``["-m", "origin_mcp"]`` as its args, that
server is updated in place (default name ``origin``). Otherwise a new server
named ``origin-mcp-kimi`` is added.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def kimi_config_dir() -> Path:
    home = Path(os.environ.get("USERPROFILE", Path.home()))
    return home / ".kimi"


def mcp_config_path() -> Path:
    return kimi_config_dir() / "mcp.json"


def load_or_create_config() -> dict:
    path = mcp_config_path()
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"{path} is not valid JSON") from exc
    return {"mcpServers": {}}


def find_existing_origin_server(servers: dict) -> str | None:
    """Return the key of an existing server whose args are ``-m origin_mcp``."""
    for key, value in servers.items():
        if not isinstance(value, dict):
            continue
        if value.get("args") == ["-m", "origin_mcp"]:
            return key
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--server-name",
        default="origin-mcp-kimi",
        help="name for the new MCP server entry (default: origin-mcp-kimi)",
    )
    parser.add_argument(
        "--new-only",
        action="store_true",
        help="always add a new server entry, never update an existing one",
    )
    args = parser.parse_args()

    config = load_or_create_config()
    servers = config.setdefault("mcpServers", {})

    python = sys.executable
    entry = {
        "command": python,
        "args": ["-m", "origin_mcp"],
    }

    if args.new_only:
        key = args.server_name
    else:
        existing = find_existing_origin_server(servers)
        key = existing if existing is not None else args.server_name

    # Preserve any extra fields (e.g. env) from an existing entry.
    old_entry = servers.get(key)
    if isinstance(old_entry, dict):
        merged = dict(old_entry)
        merged.update(entry)
        entry = merged

    servers[key] = entry

    kimi_config_dir().mkdir(parents=True, exist_ok=True)
    mcp_config_path().write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote Kimi MCP config: {mcp_config_path()}")
    print(f"Server '{key}': {python} -m origin_mcp")
    print("Restart Kimi Code CLI to load the updated server.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
