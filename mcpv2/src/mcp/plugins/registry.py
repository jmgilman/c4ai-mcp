"""
Plugin registry for automatic discovery and management of MCP plugins.

This module provides the PluginRegistry class that handles plugin discovery,
registration, lifecycle management, and dependency resolution.
"""

import importlib
import pkgutil
from typing import Any, Dict, List, Type

from src.utils.logging import get_logger

from .base import MCPPlugin


class PluginRegistry:
    """
    Registry for managing MCP plugins.
    
    Handles plugin discovery, registration, dependency resolution,
    and lifecycle management.
    """
    
    def __init__(self):
        """Initialize the plugin registry."""
        self.plugins: Dict[str, MCPPlugin] = {}
        self.plugin_classes: Dict[str, Type[MCPPlugin]] = {}
        self.logger = get_logger(__name__)
    
    def discover_plugins(self) -> List[Type[MCPPlugin]]:
        """
        Auto-discover plugins in the plugins package.
        
        Scans the src.mcp.plugins package for classes that inherit
        from MCPPlugin and automatically discovers them.
        
        Returns:
            List of discovered plugin classes
        """
        self.logger.info("Starting plugin discovery")
        plugins = []
        
        try:
            import src.mcp.plugins
            
            # Iterate through all modules in the plugins package
            for finder, name, ispkg in pkgutil.iter_modules(src.mcp.plugins.__path__):
                # Skip base classes and utility modules
                if name in ('base', 'registry', '__init__'):
                    continue
                    
                try:
                    # Import the module
                    module = importlib.import_module(f'src.mcp.plugins.{name}')
                    self.logger.debug("Scanning module for plugins", module=name)
                    
                    # Look for plugin classes in the module
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        
                        # Check if it's a plugin class
                        if (isinstance(attr, type) and 
                            issubclass(attr, MCPPlugin) and 
                            attr != MCPPlugin):
                            
                            plugins.append(attr)
                            # Create temporary instance to get name
                            temp_instance = attr()
                            plugin_name = temp_instance.name
                            self.plugin_classes[plugin_name] = attr
                            self.logger.info("Discovered plugin class", 
                                           plugin=plugin_name, 
                                           module=name,
                                           class_name=attr_name)
                            
                except Exception as e:
                    self.logger.error("Failed to load plugin module", 
                                    module=name, 
                                    error=str(e),
                                    exc_info=True)
                    continue
                    
        except Exception as e:
            self.logger.error("Failed to discover plugins", 
                            error=str(e),
                            exc_info=True)
        
        self.logger.info("Plugin discovery completed", 
                        plugins_found=len(plugins))
        return plugins
    
    def register_plugin(self, plugin_class: Type[MCPPlugin], config: Any) -> None:
        """
        Register a plugin instance.
        
        Creates an instance of the plugin class, initializes it with
        the provided configuration, and stores it in the registry.
        
        Args:
            plugin_class: The plugin class to instantiate
            config: Application configuration to pass to the plugin
            
        Raises:
            ValueError: If plugin is already registered or disabled
            Exception: If plugin initialization fails
        """
        try:
            # Create plugin instance
            plugin = plugin_class()
            plugin_name = plugin.name
            
            # Check if plugin is enabled
            if not plugin.enabled:
                self.logger.info("Skipping disabled plugin", plugin=plugin_name)
                return
            
            # Check if already registered
            if plugin_name in self.plugins:
                raise ValueError(f"Plugin '{plugin_name}' is already registered")
            
            self.logger.info("Registering plugin", 
                           plugin=plugin_name, 
                           version=plugin.version)
            
            # Initialize the plugin
            plugin.initialize(config)
            
            # Register in the registry
            self.plugins[plugin_name] = plugin
            
            self.logger.info("Successfully registered plugin", 
                           plugin=plugin_name,
                           tools_count=len(plugin.get_tools()))
            
        except Exception as e:
            self.logger.error("Failed to register plugin", 
                            plugin=plugin_class.__name__,
                            error=str(e),
                            exc_info=True)
            raise
    
    def register_all_plugins(self, config: Any) -> None:
        """
        Discover and register all available plugins.
        
        Performs plugin discovery and registers all found plugins
        with dependency resolution.
        
        Args:
            config: Application configuration to pass to plugins
        """
        self.logger.info("Starting plugin registration")
        
        # Discover all available plugins
        plugin_classes = self.discover_plugins()
        
        if not plugin_classes:
            self.logger.warning("No plugins found to register")
            return
        
        # Register plugins (with basic dependency handling)
        registered_count = 0
        failed_count = 0
        
        for plugin_class in plugin_classes:
            try:
                self.register_plugin(plugin_class, config)
                registered_count += 1
            except Exception as e:
                self.logger.error("Failed to register plugin", 
                                plugin=plugin_class.__name__,
                                error=str(e))
                failed_count += 1
                continue
        
        self.logger.info("Plugin registration completed", 
                        registered=registered_count,
                        failed=failed_count,
                        total=len(plugin_classes))
    
    def register_tools_with_server(self, server: Any) -> None:
        """
        Register all plugin tools with the FastMCP server.
        
        Iterates through all registered plugins and calls their
        register_tools method to register tools with the server.
        
        Args:
            server: FastMCP server instance
        """
        self.logger.info("Registering plugin tools with server")
        
        tools_registered = 0
        
        for plugin_name, plugin in self.plugins.items():
            try:
                self.logger.debug("Registering tools for plugin", plugin=plugin_name)
                plugin.register_tools(server)
                
                tool_count = len(plugin.get_tools())
                tools_registered += tool_count
                
                self.logger.info("Registered plugin tools", 
                               plugin=plugin_name,
                               tools_count=tool_count)
                
            except Exception as e:
                self.logger.error("Failed to register tools for plugin", 
                                plugin=plugin_name,
                                error=str(e),
                                exc_info=True)
                continue
        
        self.logger.info("Tool registration completed", 
                        total_tools=tools_registered)
    
    def get_plugin(self, name: str) -> MCPPlugin:
        """
        Get a registered plugin by name.
        
        Args:
            name: Plugin name
            
        Returns:
            The requested plugin instance
            
        Raises:
            KeyError: If plugin is not registered
        """
        if name not in self.plugins:
            raise KeyError(f"Plugin '{name}' is not registered")
        return self.plugins[name]
    
    def list_plugins(self) -> List[str]:
        """
        List all registered plugin names.
        
        Returns:
            List of plugin names currently registered
        """
        return list(self.plugins.keys())
    
    def get_plugin_info(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all registered plugins.
        
        Returns:
            Dictionary mapping plugin names to their metadata
        """
        info = {}
        
        for name, plugin in self.plugins.items():
            info[name] = {
                "name": plugin.name,
                "version": plugin.version,
                "enabled": plugin.enabled,
                "tools": [tool.model_dump() for tool in plugin.get_tools()],
                "dependencies": plugin.get_dependencies()
            }
        
        return info
    
    def cleanup_plugins(self) -> None:
        """
        Clean up all registered plugins.
        
        Calls the cleanup method on all plugins for graceful shutdown.
        """
        self.logger.info("Cleaning up plugins")
        
        for plugin_name, plugin in self.plugins.items():
            try:
                self.logger.debug("Cleaning up plugin", plugin=plugin_name)
                plugin.cleanup()
            except Exception as e:
                self.logger.error("Error cleaning up plugin", 
                                plugin=plugin_name,
                                error=str(e),
                                exc_info=True)
        
        self.logger.info("Plugin cleanup completed")