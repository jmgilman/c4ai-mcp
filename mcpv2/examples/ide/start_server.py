#!/usr/bin/env python3
"""
MCP Server startup script for IDE integration.

This script starts the Crawl4AI MCP server for use with IDEs like Cursor.
"""

import signal
import sys

# Import from the installed package using the correct module structure
from src.config import Config
from src.mcp.fastmcp_setup import create_fastmcp_server, register_crawl4ai_tools
from src.utils.logging import setup_logging


def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    print("MCP Server shutting down...", file=sys.stderr)
    sys.exit(0)


def main():
    """Main entry point for IDE integration."""
    # Set up signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        # Create minimal config for IDE usage
        config = Config(
            openrouter={"api_key": "test"},
            supabase={"url": "https://test.supabase.co", "key": "test"},
        )

        # Setup logging
        setup_logging(config.server.log_level)

        # Create FastMCP server directly
        server = create_fastmcp_server("crawl4ai-mcp")

        # Register tools
        register_crawl4ai_tools(server, config)

        # Start the server - this will run until interrupted
        # The server communicates via stdio for IDE integration
        server.run()

    except KeyboardInterrupt:
        print("MCP Server stopped by user", file=sys.stderr)
    except Exception as e:
        print(f"Error starting MCP server: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
