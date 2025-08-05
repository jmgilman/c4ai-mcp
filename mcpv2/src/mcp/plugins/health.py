"""
Health check plugin for MCP server.

This plugin provides server health monitoring and status reporting
functionality for the MCP server and its components.
"""

from datetime import UTC, datetime
from typing import Any, Dict, List

from src.config import Config
from src.utils.logging import get_logger

from .base import MCPPlugin, ToolMetadata


class HealthPlugin(MCPPlugin):
    """
    Plugin providing health check and monitoring tools.
    
    This plugin handles server health monitoring including:
    - Basic health status checks
    - Component availability verification
    - Configuration validation
    """
    
    def __init__(self):
        """Initialize the health plugin."""
        self.config: Config | None = None
        self.logger = get_logger(__name__)
    
    @property
    def name(self) -> str:
        """Get plugin name."""
        return "health"
    
    @property
    def version(self) -> str:
        """Get plugin version."""
        return "1.0.0"
    
    def initialize(self, config: Config) -> None:
        """
        Initialize the plugin with configuration.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.logger.info("Health plugin initialized successfully")
    
    def get_tools(self) -> List[ToolMetadata]:
        """
        Get metadata for health tools.
        
        Returns:
            List of tool metadata for health operations
        """
        return [
            ToolMetadata(
                name="health_check",
                description="Check the health status of the MCP server",
                parameters={}
            )
        ]
    
    def register_tools(self, server: Any) -> None:
        """
        Register health tools with the FastMCP server.
        
        Args:
            server: FastMCP server instance
        """
        if not self.config:
            raise RuntimeError("Plugin not initialized - config not available")
        
        @server.tool()  # type: ignore[misc]
        def health_check() -> str:
            """Check the health status of the MCP server."""
            self.logger.debug("Executing health check")

            # Basic health check - in the future this could check:
            # - Database connectivity
            # - External API availability
            # - Resource usage
            # - Configuration validity
            # - Plugin status

            health_status = {
                "status": "healthy",
                "server": "running",
                "config": "valid",
                "plugins": self._check_plugin_health(),
                "timestamp": self._get_timestamp(),
            }

            return f"Server is healthy. Status: {health_status}"
    
    def _check_plugin_health(self) -> Dict[str, str]:
        """
        Check the health of other system components.
        
        Returns:
            Dictionary of component health statuses
        """
        # Basic health checks for system components
        health = {}
        
        try:
            # Check configuration health
            if self.config:
                health["config"] = "valid"
            else:
                health["config"] = "missing"
            
            # Check logging system
            try:
                self.logger.debug("Health check logging test")
                health["logging"] = "functional"
            except Exception:
                health["logging"] = "error"
            
            # Add more component checks as needed
            health["crawler_config"] = "valid" if self.config and hasattr(self.config, 'crawling') else "missing"
            
        except Exception as e:
            self.logger.error("Error during plugin health check", 
                            error=str(e),
                            exc_info=True)
            health["health_check"] = "error"
        
        return health
    
    def _get_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.

        Returns:
            Current timestamp as ISO string
        """
        return datetime.now(UTC).isoformat()
    
    def cleanup(self) -> None:
        """Clean up health plugin resources."""
        self.logger.info("Health plugin cleaned up successfully")