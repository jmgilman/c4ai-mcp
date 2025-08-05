"""
Crawling plugin for MCP server.

This plugin provides web crawling functionality including single page
and multiple page crawling with content storage.
"""

from datetime import UTC, datetime
from typing import Any, Dict, List
from urllib.parse import urlparse

from src.config import Config
from src.crawling.crawler import Crawl4AICrawler
from src.utils.logging import get_logger

from .base import MCPPlugin, ToolMetadata


class CrawlingPlugin(MCPPlugin):
    """
    Plugin providing web crawling tools.
    
    This plugin handles web page crawling operations including:
    - Single page crawling
    - Multiple page crawling
    - Content validation and storage
    """
    
    def __init__(self):
        """Initialize the crawling plugin."""
        self.crawler: Crawl4AICrawler | None = None
        self.config: Config | None = None
        self.logger = get_logger(__name__)
    
    @property
    def name(self) -> str:
        """Get plugin name."""
        return "crawling"
    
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
        self.logger.info("Crawling plugin initialized successfully")
    
    def get_tools(self) -> List[ToolMetadata]:
        """
        Get metadata for crawling tools.
        
        Returns:
            List of tool metadata for crawling operations
        """
        return [
            ToolMetadata(
                name="crawl_single_page",
                description="Crawl a single web page and store its content",
                parameters={
                    "url": {
                        "type": "string",
                        "description": "URL of the web page to crawl",
                        "required": True
                    }
                }
            ),
            ToolMetadata(
                name="crawl_multiple_pages", 
                description="Crawl multiple web pages concurrently",
                parameters={
                    "urls": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of URLs to crawl",
                        "required": True
                    }
                }
            )
        ]
    
    def register_tools(self, server: Any) -> None:
        """
        Register crawling tools with the FastMCP server.
        
        Args:
            server: FastMCP server instance
        """
        if not self.crawler:
            raise RuntimeError("Plugin not initialized - crawler not available")
        
        @server.tool()  # type: ignore[misc]
        async def crawl_single_page(url: str) -> Dict[str, Any]:
            """
            Crawl a single web page and store its content in memory.

            This tool is ideal for quickly retrieving content from a specific URL without following links.
            The content is stored in memory for later retrieval and querying.

            Args:
                url: URL of the web page to crawl

            Returns:
                Summary of the crawling operation and storage information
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

        @server.tool()  # type: ignore[misc]
        async def crawl_multiple_pages(urls: List[str]) -> Dict[str, Any]:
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
        return datetime.now(UTC).isoformat()
    
    def cleanup(self) -> None:
        """Clean up crawling resources."""
        if self.crawler:
            # The crawler doesn't have explicit cleanup methods,
            # but we can clear any stored data
            try:
                self.crawler.clear_storage()
                self.logger.info("Crawling plugin cleaned up successfully")
            except Exception as e:
                self.logger.error("Error during crawling plugin cleanup", 
                                error=str(e),
                                exc_info=True)