#!/bin/bash
# Wrapper script to start the MCP server from the correct directory

cd "$(dirname "$0")"
uv run python examples/ide/start_server.py