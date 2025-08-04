"""
FastMCP server setup and tool registration.

This module handles the creation and configuration of the FastMCP server
to avoid circular imports between server.py and tools.py.
"""

from typing import Any

from src.config import Config
from src.utils.logging import get_logger


def create_fastmcp_server(name: str = "crawl4ai-mcp"):
    """
    Create a FastMCP server instance.

    Args:
        name: Server name

    Returns:
        Configured FastMCP server instance
    """
    # Import here to avoid circular import
    from mcp.server.fastmcp import FastMCP

    return FastMCP(name)


def register_crawl4ai_tools(server, config: Config) -> Any:
    """
    Register Crawl4AI tools with the FastMCP server.

    Args:
        server: FastMCP server instance
        config: Application configuration

    Returns:
        Tools instance
    """
    # Import here to avoid circular import
    from src.mcp.tools import Crawl4AITools

    logger = get_logger(__name__)
    logger.info("Registering Crawl4AI tools with FastMCP server")

    tools = Crawl4AITools(server, config)
    logger.info("Crawl4AI tools registered successfully")

    return tools
