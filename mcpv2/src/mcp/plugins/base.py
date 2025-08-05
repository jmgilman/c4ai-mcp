"""
Base plugin interface for MCP plugins.

This module defines the base classes and interfaces that all MCP plugins
must implement to be compatible with the plugin system.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List

from pydantic import BaseModel


class ToolMetadata(BaseModel):
    """Metadata for a tool provided by a plugin."""
    
    name: str
    description: str
    parameters: Dict[str, Any]


class MCPPlugin(ABC):
    """
    Base class for MCP plugins.
    
    All plugins must inherit from this class and implement the required methods.
    This provides a standard interface for tool registration and lifecycle management.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Get the plugin name.
        
        Returns:
            Unique identifier for this plugin
        """
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """
        Get the plugin version.
        
        Returns:
            Version string (e.g., "1.0.0")
        """
        pass
    
    @abstractmethod
    def get_tools(self) -> List[ToolMetadata]:
        """
        Get metadata for all tools this plugin provides.
        
        Returns:
            List of tool metadata describing available tools
        """
        pass
    
    @abstractmethod
    def register_tools(self, server: Any) -> None:
        """
        Register all tools with the FastMCP server.
        
        This method should use the FastMCP @server.tool() decorator
        to register tool implementations.
        
        Args:
            server: FastMCP server instance
        """
        pass
    
    def initialize(self, config: Any) -> None:
        """
        Initialize the plugin with configuration.
        
        Called during plugin registration. Override to perform
        any necessary setup, resource allocation, or configuration.
        
        Args:
            config: Application configuration object
        """
        pass
    
    def cleanup(self) -> None:
        """
        Clean up plugin resources.
        
        Called during server shutdown. Override to perform
        any necessary cleanup, resource deallocation, etc.
        """
        pass
    
    @property
    def enabled(self) -> bool:
        """
        Check if the plugin is enabled.
        
        Returns:
            True if plugin should be active, False otherwise
        """
        return True
    
    def get_dependencies(self) -> List[str]:
        """
        Get list of plugin dependencies.
        
        Returns:
            List of plugin names this plugin depends on
        """
        return []