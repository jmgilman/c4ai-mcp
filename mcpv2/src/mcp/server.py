"""
MCP Server implementation for Crawl4AI.

This module provides the core MCP server functionality using the FastMCP framework.
"""

import logging
from typing import Any

from src.config import Config
from src.utils.logging import setup_logging
from src.mcp.fastmcp_setup import create_fastmcp_server, register_crawl4ai_tools


class Crawl4AIMCPServer:
    """Main MCP server for Crawl4AI functionality."""

    def __init__(self, config: Config):
        """
        Initialize the MCP server.

        Args:
            config: Application configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.server: Any | None = None
        self.tools: Any | None = None

        # Initialize the FastMCP server
        self._create_server()

    def _create_server(self) -> None:
        """Create and configure the FastMCP server."""
        self.logger.info("Creating FastMCP server")

        # Create FastMCP server using the setup module
        self.server = create_fastmcp_server("crawl4ai-mcp")

        # Register tools using the setup module
        self.tools = register_crawl4ai_tools(self.server, self.config)

        self.logger.info("FastMCP server created successfully")

    async def start(self) -> None:
        """Start the MCP server."""
        self.logger.info("Starting Crawl4AI MCP Server")

        # Setup logging
        setup_logging(self.config.server.log_level)

        # Run the server using FastMCP's run method
        self.logger.info("Starting server on stdio transport")
        if self.server:
            self.server.run()

    async def stop(self) -> None:
        """Stop the MCP server gracefully."""
        self.logger.info("Stopping Crawl4AI MCP Server")
        # FastMCP handles graceful shutdown automatically
        if self.server:
            # The server will stop when the transport is closed
            pass


async def create_server(config: Config) -> Crawl4AIMCPServer:
    """
    Create and configure an MCP server instance.

    Args:
        config: Application configuration

    Returns:
        Configured MCP server instance
    """
    return Crawl4AIMCPServer(config)


async def run_server(config: Config) -> None:
    """
    Run the MCP server with the given configuration.

    Args:
        config: Application configuration
    """
    server = await create_server(config)
    await server.start()
