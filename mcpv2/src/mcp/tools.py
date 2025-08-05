"""
MCP Tools implementation for Crawl4AI.

This module provides the MCP tool implementations using the FastMCP framework.
"""

from datetime import UTC
from typing import Any
from urllib.parse import urlparse

from src.config import Config
from src.crawling.crawler import Crawl4AICrawler
from src.utils.logging import get_logger


class Crawl4AITools:
    """MCP tools for Crawl4AI functionality."""

    def __init__(self, server: Any, config: Config):
        """
        Initialize the MCP tools.

        Args:
            server: FastMCP server instance
            config: Application configuration
        """
        self.server = server
        self.config = config
        self.logger = get_logger(__name__)

        # Initialize crawler with configuration
        self.crawler = Crawl4AICrawler(config.crawling)

        # Register all tools
        self._register_tools()

    def _register_tools(self) -> None:
        """Register all available MCP tools using FastMCP decorators."""
        self.logger.info("Registering MCP tools")

        # Register health check tool
        @self.server.tool()  # type: ignore[misc]
        def health_check() -> str:
            """Check the health status of the MCP server."""
            self.logger.debug("Executing health check")

            # Basic health check - in the future this could check:
            # - Database connectivity
            # - External API availability
            # - Resource usage
            # - Configuration validity

            health_status = {
                "status": "healthy",
                "server": "running",
                "config": "valid",
                "timestamp": self._get_timestamp(),
            }

            return f"Server is healthy. Status: {health_status}"

        # Register crawl_single_page tool
        @self.server.tool()  # type: ignore[misc]
        async def crawl_single_page(url: str) -> dict[str, Any]:
            """
            Crawl a single web page and store its content in Supabase.

            This tool is ideal for quickly retrieving content from a specific URL without following links.
            The content is stored in Supabase for later retrieval and querying.

            Args:
                url: URL of the web page to crawl

            Returns:
                Summary of the crawling operation and storage in Supabase
            """
            self.logger.info("Executing crawl_single_page", url=url)

            try:
                # Validate URL
                self._validate_url(url)

                # Use the crawler to crawl the page
                result = await self.crawler.crawl_single_page(url)

                # Get metrics for reporting
                metrics = self.crawler.get_metrics()
                storage_stats = self.crawler.get_storage_stats()

                response = {
                    "status": "success" if result.success else "error",
                    "url": url,
                    "message": "Crawl operation completed successfully"
                    if result.success
                    else f"Crawl failed: {result.error_message}",
                    "content_length": len(result.markdown) if result.success else 0,
                    "chunks_created": storage_stats.get("total_chunks", 0),
                    "storage_location": "memory",  # MVP uses in-memory storage
                    "success_rate": f"{metrics.success_rate:.1f}%",
                    "pages_crawled": metrics.pages_crawled,
                    "total_content_length": metrics.total_content_length,
                    "timestamp": self._get_timestamp(),
                }

                self.logger.info(
                    "crawl_single_page completed successfully", url=url, result=response
                )
                return response

            except ValueError as e:
                self.logger.error("Invalid URL provided", url=url, error=str(e))
                return {
                    "status": "error",
                    "url": url,
                    "error": "Invalid URL format",
                    "message": str(e),
                    "timestamp": self._get_timestamp(),
                }
            except Exception as e:
                self.logger.error(
                    "Unexpected error in crawl_single_page",
                    url=url,
                    error=str(e),
                    exc_info=True,
                )
                return {
                    "status": "error",
                    "url": url,
                    "error": "Internal server error",
                    "message": "An unexpected error occurred during crawling",
                    "timestamp": self._get_timestamp(),
                }

        self.logger.info("Registered crawl_single_page tool")

        # Register crawl_multiple_pages tool
        @self.server.tool()  # type: ignore[misc]
        async def crawl_multiple_pages(urls: list[str]) -> dict[str, Any]:
            """
            Crawl multiple web pages concurrently and store their content.

            This tool crawls multiple URLs in parallel for efficient batch processing.
            The content is stored in memory for later retrieval and querying.

            Args:
                urls: List of URLs to crawl

            Returns:
                Summary of the crawling operation and storage information
            """
            self.logger.info("Executing crawl_multiple_pages", url_count=len(urls))

            try:
                # Validate all URLs
                for url in urls:
                    self._validate_url(url)

                # Use the crawler to crawl multiple pages
                url_chunks = await self.crawler.crawl_multiple_pages(urls)

                # Get metrics for reporting
                metrics = self.crawler.get_metrics()
                storage_stats = self.crawler.get_storage_stats()

                # Count successful crawls
                successful_crawls = sum(1 for chunks in url_chunks.values() if chunks)

                response = {
                    "status": "success",
                    "urls_requested": len(urls),
                    "urls_crawled_successfully": successful_crawls,
                    "total_chunks_created": storage_stats.get("total_chunks", 0),
                    "storage_location": "memory",
                    "success_rate": f"{metrics.success_rate:.1f}%",
                    "pages_crawled": metrics.pages_crawled,
                    "total_content_length": metrics.total_content_length,
                    "duration_seconds": metrics.duration,
                    "timestamp": self._get_timestamp(),
                }

                self.logger.info(
                    "crawl_multiple_pages completed successfully",
                    url_count=len(urls),
                    result=response,
                )
                return response

            except ValueError as e:
                self.logger.error("Invalid URL provided", error=str(e))
                return {
                    "status": "error",
                    "error": "Invalid URL format",
                    "message": str(e),
                    "timestamp": self._get_timestamp(),
                }
            except Exception as e:
                self.logger.error(
                    "Unexpected error in crawl_multiple_pages",
                    error=str(e),
                    exc_info=True,
                )
                return {
                    "status": "error",
                    "error": "Internal server error",
                    "message": "An unexpected error occurred during crawling",
                    "timestamp": self._get_timestamp(),
                }

        # Register get_crawl_metrics tool
        @self.server.tool()  # type: ignore[misc]
        def get_crawl_metrics() -> dict[str, Any]:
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

        # Register enhanced metrics tool
        @self.server.tool()  # type: ignore[misc]
        def get_enhanced_crawl_stats() -> dict[str, Any]:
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

        # Register clear_crawl_data tool
        @self.server.tool()  # type: ignore[misc]
        def clear_crawl_data() -> dict[str, Any]:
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

    def _validate_url(self, url: str) -> None:
        """
        Validate that the provided URL is properly formatted.

        Args:
            url: URL to validate

        Raises:
            ValueError: If URL is invalid
        """
        if not url or not url.strip():
            raise ValueError("URL cannot be empty")

        url = url.strip()

        # Basic URL validation
        try:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                raise ValueError("URL must include scheme (http/https) and domain")

            if parsed.scheme not in ("http", "https"):
                raise ValueError("URL must use HTTP or HTTPS protocol")

        except Exception as e:
            raise ValueError(f"Invalid URL format: {str(e)}") from e

    def _get_timestamp(self) -> str:
        """
        Get current timestamp in ISO format.

        Returns:
            Current timestamp as ISO string
        """
        from datetime import datetime

        return datetime.now(UTC).isoformat()


def register_tools(server: Any, config: Config) -> Crawl4AITools:
    """
    Register all MCP tools with the server.

    Args:
        server: FastMCP server instance
        config: Application configuration

    Returns:
        Tools instance for potential future use
    """
    return Crawl4AITools(server, config)
