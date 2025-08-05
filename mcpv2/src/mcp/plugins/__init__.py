"""
MCP Plugins package.

This package contains the plugin system for the MCP server, allowing
easy extension with new tools and functionality.
"""

from .base import MCPPlugin, ToolMetadata
from .registry import PluginRegistry

__all__ = ["MCPPlugin", "ToolMetadata", "PluginRegistry"]