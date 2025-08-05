"""
FastMCP server setup and plugin registration.

This module handles the creation and configuration of the FastMCP server
using the new plugin architecture for extensible tool registration.
"""

from typing import Any

from src.config import Config
from src.mcp.plugins.registry import PluginRegistry
from src.utils.logging import get_logger


def create_fastmcp_server(name: str = "crawl4ai-mcp") -> Any:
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


def register_plugins_with_server(server: Any, config: Config) -> PluginRegistry:
    """
    Register all available plugins with the FastMCP server.

    This function replaces the old register_crawl4ai_tools function and
    uses the new plugin architecture for extensible tool registration.

    Args:
        server: FastMCP server instance
        config: Application configuration

    Returns:
        Plugin registry instance containing all registered plugins
    """
    logger = get_logger(__name__)
    logger.info("Starting plugin-based tool registration with FastMCP server")

    try:
        # Create plugin registry
        registry = PluginRegistry()
        
        # Discover and register all plugins
        registry.register_all_plugins(config)
        
        # Register all plugin tools with the server
        registry.register_tools_with_server(server)
        
        logger.info("Plugin-based tool registration completed successfully",
                   plugins_registered=len(registry.list_plugins()))
        
        return registry
        
    except Exception as e:
        logger.error("Failed to register plugins with server", 
                    error=str(e),
                    exc_info=True)
        raise


# Maintain backward compatibility
def register_crawl4ai_tools(server: Any, config: Config) -> Any:
    """
    Legacy function for backward compatibility.
    
    This function is deprecated and will be removed in a future version.
    Use register_plugins_with_server instead.

    Args:
        server: FastMCP server instance
        config: Application configuration

    Returns:
        Plugin registry instance
    """
    logger = get_logger(__name__)
    logger.warning("Using deprecated register_crawl4ai_tools function. "
                  "Please update to use register_plugins_with_server.")
    
    return register_plugins_with_server(server, config)
