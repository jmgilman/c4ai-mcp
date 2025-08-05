"""
Metrics plugin for MCP server.

This plugin provides crawling metrics and statistics functionality
including basic metrics, enhanced stats, and data management.
"""

from datetime import UTC, datetime
from typing import Any, Dict, List

from src.config import Config
from src.crawling.crawler import Crawl4AICrawler
from src.utils.logging import get_logger

from .base import MCPPlugin, ToolMetadata


class MetricsPlugin(MCPPlugin):
    """
    Plugin providing crawling metrics and statistics tools.
    
    This plugin handles metrics collection and reporting including:
    - Basic crawling metrics
    - Enhanced statistics with memory usage
    - Data clearing and reset operations
    """
    
    def __init__(self):
        """Initialize the metrics plugin."""
        self.crawler: Crawl4AICrawler | None = None
        self.config: Config | None = None
        self.logger = get_logger(__name__)
    
    @property
    def name(self) -> str:
        """Get plugin name."""
        return "metrics"
    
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
        self.crawler = Crawl4AICrawler(config.crawling)
        self.logger.info("Metrics plugin initialized successfully")
    
    def get_tools(self) -> List[ToolMetadata]:
        """
        Get metadata for metrics tools.
        
        Returns:
            List of tool metadata for metrics operations
        """
        return [
            ToolMetadata(
                name="get_crawl_metrics",
                description="Get current crawling metrics and statistics",
                parameters={}
            ),
            ToolMetadata(
                name="get_enhanced_crawl_stats",
                description="Get comprehensive crawling statistics including memory usage",
                parameters={}
            ),
            ToolMetadata(
                name="clear_crawl_data",
                description="Clear all stored crawl data and reset metrics",
                parameters={}
            )
        ]
    
    def register_tools(self, server: Any) -> None:
        """
        Register metrics tools with the FastMCP server.
        
        Args:
            server: FastMCP server instance
        """
        if not self.crawler:
            raise RuntimeError("Plugin not initialized - crawler not available")
        
        @server.tool()  # type: ignore[misc]
        def get_crawl_metrics() -> Dict[str, Any]:
            """
            Get current crawling metrics and statistics.

            Returns:
                Current crawling metrics and storage statistics
            """
            self.logger.info("Executing get_crawl_metrics")

            try:
                metrics = self.crawler.get_metrics()
                storage_stats = self.crawler.get_storage_stats()

                response = {
                    "status": "success",
                    "metrics": {
                        "pages_crawled": metrics.pages_crawled,
                        "success_count": metrics.success_count,
                        "error_count": metrics.error_count,
                        "success_rate": f"{metrics.success_rate:.1f}%",
                        "total_content_length": metrics.total_content_length,
                        "duration_seconds": metrics.duration,
                        "errors": metrics.errors,
                    },
                    "storage": storage_stats,
                    "timestamp": self._get_timestamp(),
                }

                self.logger.info(
                    "get_crawl_metrics completed successfully", result=response
                )
                return response

            except Exception as e:
                self.logger.error(
                    "Unexpected error in get_crawl_metrics",
                    error=str(e),
                    exc_info=True,
                )
                return {
                    "status": "error",
                    "error": "Internal server error",
                    "message": "An unexpected error occurred while retrieving metrics",
                    "timestamp": self._get_timestamp(),
                }

        @server.tool()  # type: ignore[misc]
        def get_enhanced_crawl_stats() -> Dict[str, Any]:
            """
            Get comprehensive crawling statistics including memory usage and configuration.

            Returns:
                Enhanced crawling metrics, memory info, and configuration details
            """
            self.logger.info("Executing get_enhanced_crawl_stats")

            try:
                enhanced_stats = self.crawler.get_enhanced_stats()

                response = {
                    "status": "success",
                    "enhanced_stats": enhanced_stats,
                    "timestamp": self._get_timestamp(),
                }

                self.logger.info(
                    "get_enhanced_crawl_stats completed successfully", result=response
                )
                return response

            except Exception as e:
                self.logger.error(
                    "Unexpected error in get_enhanced_crawl_stats",
                    error=str(e),
                    exc_info=True,
                )
                return {
                    "status": "error",
                    "error": "Internal server error",
                    "message": "An unexpected error occurred while retrieving enhanced stats",
                    "timestamp": self._get_timestamp(),
                }

        @server.tool()  # type: ignore[misc]
        def clear_crawl_data() -> Dict[str, Any]:
            """
            Clear all stored crawl data and reset metrics.

            Returns:
                Confirmation of data clearing operation
            """
            self.logger.info("Executing clear_crawl_data")

            try:
                self.crawler.clear_storage()
                self.crawler.reset_metrics()

                response = {
                    "status": "success",
                    "message": "All crawl data and metrics have been cleared",
                    "timestamp": self._get_timestamp(),
                }

                self.logger.info(
                    "clear_crawl_data completed successfully", result=response
                )
                return response

            except Exception as e:
                self.logger.error(
                    "Unexpected error in clear_crawl_data",
                    error=str(e),
                    exc_info=True,
                )
                return {
                    "status": "error",
                    "error": "Internal server error",
                    "message": "An unexpected error occurred while clearing data",
                    "timestamp": self._get_timestamp(),
                }
    
    def _get_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.

        Returns:
            Current timestamp as ISO string
        """
        return datetime.now(UTC).isoformat()
    
    def get_dependencies(self) -> List[str]:
        """
        Get list of plugin dependencies.
        
        The metrics plugin depends on crawling operations being available,
        but since it uses the same crawler instance, no explicit dependency needed.
        
        Returns:
            Empty list - no dependencies
        """
        return []
    
    def cleanup(self) -> None:
        """Clean up metrics resources."""
        if self.crawler:
            try:
                # Get final metrics before cleanup
                metrics = self.crawler.get_metrics()
                self.logger.info("Final metrics before cleanup", 
                               pages_crawled=metrics.pages_crawled,
                               success_rate=f"{metrics.success_rate:.1f}%")
                self.logger.info("Metrics plugin cleaned up successfully")
            except Exception as e:
                self.logger.error("Error during metrics plugin cleanup", 
                                error=str(e),
                                exc_info=True)