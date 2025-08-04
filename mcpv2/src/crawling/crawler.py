"""
Basic crawling infrastructure for Crawl4AI MCP Server.

This module provides the core crawling functionality including:
- AsyncWebCrawler integration
- Content extraction and processing
- Basic chunking functionality
- In-memory content storage for MVP
- Performance metrics and logging
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    CacheMode,
    CrawlResult,
    DefaultMarkdownGenerator,
    PruningContentFilter,
)
from crawl4ai.content_filter_strategy import PruningContentFilter

from src.config import CrawlingConfig
from src.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class CrawlMetrics:
    """Metrics for crawling operations."""

    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    pages_crawled: int = 0
    total_content_length: int = 0
    success_count: int = 0
    error_count: int = 0
    errors: List[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        """Get crawl duration in seconds."""
        end = self.end_time or datetime.now()
        return (end - self.start_time).total_seconds()

    @property
    def success_rate(self) -> float:
        """Get success rate as percentage."""
        total = self.success_count + self.error_count
        return (self.success_count / total * 100) if total > 0 else 0.0

    def add_error(self, error: str) -> None:
        """Add an error to the metrics."""
        self.error_count += 1
        self.errors.append(error)

    def add_success(self, content_length: int) -> None:
        """Add a successful crawl to the metrics."""
        self.success_count += 1
        self.pages_crawled += 1
        self.total_content_length += content_length


@dataclass
class CrawlChunk:
    """Represents a chunk of crawled content."""

    url: str
    title: str
    content: str
    chunk_index: int
    total_chunks: int
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)


class ContentChunker:
    """Basic content chunking functionality."""

    def __init__(self, chunk_size: int = 1000, overlap: int = 100):
        """
        Initialize the content chunker.

        Args:
            chunk_size: Maximum size of each chunk in characters
            overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_content(
        self, content: str, url: str, title: str = ""
    ) -> List[CrawlChunk]:
        """
        Split content into chunks.

        Args:
            content: The content to chunk
            url: Source URL
            title: Page title

        Returns:
            List of CrawlChunk objects
        """
        if not content:
            return []

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(content):
            end = start + self.chunk_size

            # If this isn't the last chunk, try to break at a word boundary
            if end < len(content):
                # Look for the last space or newline before the end
                last_space = content.rfind(" ", start, end)
                last_newline = content.rfind("\n", start, end)
                break_point = max(last_space, last_newline)

                if break_point > start:
                    end = break_point + 1

            chunk_content = content[start:end].strip()
            if chunk_content:
                chunk = CrawlChunk(
                    url=url,
                    title=title,
                    content=chunk_content,
                    chunk_index=chunk_index,
                    total_chunks=0,  # Will be updated after all chunks are created
                    metadata={
                        "chunk_size": len(chunk_content),
                        "start_char": start,
                        "end_char": end,
                    },
                )
                chunks.append(chunk)
                chunk_index += 1

            # Move start position, accounting for overlap
            start = max(start + 1, end - self.overlap)

        # Update total_chunks for all chunks
        for chunk in chunks:
            chunk.total_chunks = len(chunks)

        return chunks


class InMemoryContentStorage:
    """Simple in-memory content storage for MVP."""

    def __init__(self):
        """Initialize the storage."""
        self._chunks: List[CrawlChunk] = []
        self._urls: Dict[str, List[CrawlChunk]] = {}

    def store_chunks(self, chunks: List[CrawlChunk]) -> None:
        """
        Store chunks in memory.

        Args:
            chunks: List of chunks to store
        """
        for chunk in chunks:
            self._chunks.append(chunk)
            if chunk.url not in self._urls:
                self._urls[chunk.url] = []
            self._urls[chunk.url].append(chunk)

    def get_chunks_by_url(self, url: str) -> List[CrawlChunk]:
        """
        Get all chunks for a specific URL.

        Args:
            url: The URL to search for

        Returns:
            List of chunks for the URL
        """
        return self._urls.get(url, [])

    def get_all_chunks(self) -> List[CrawlChunk]:
        """
        Get all stored chunks.

        Returns:
            List of all chunks
        """
        return self._chunks.copy()

    def clear(self) -> None:
        """Clear all stored content."""
        self._chunks.clear()
        self._urls.clear()

    def get_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics.

        Returns:
            Dictionary with storage stats
        """
        return {
            "total_chunks": len(self._chunks),
            "unique_urls": len(self._urls),
            "total_content_length": sum(len(chunk.content) for chunk in self._chunks),
        }


class Crawl4AICrawler:
    """Main crawler class that integrates Crawl4AI functionality."""

    def __init__(self, config: CrawlingConfig):
        """
        Initialize the crawler.

        Args:
            config: Crawling configuration
        """
        self.config = config
        self.chunker = ContentChunker(
            chunk_size=config.chunk_size, overlap=config.chunk_overlap
        )
        self.storage = InMemoryContentStorage()
        self.metrics = CrawlMetrics()

        # Configure browser settings
        self.browser_config = BrowserConfig(
            headless=config.headless,
            verbose=config.verbose,
            java_script_enabled=config.javascript_enabled,
        )

        # Configure crawler settings
        self.crawler_config = CrawlerRunConfig(
            cache_mode=CacheMode.ENABLED if config.use_cache else CacheMode.BYPASS,
            word_count_threshold=config.word_count_threshold,
            excluded_tags=config.excluded_tags,
            remove_overlay_elements=config.remove_overlays,
            markdown_generator=DefaultMarkdownGenerator(
                content_filter=PruningContentFilter(
                    threshold=config.content_threshold,
                    threshold_type="fixed",
                    min_word_threshold=config.min_word_threshold,
                )
            ),
        )

    async def crawl_single_page(self, url: str) -> CrawlResult:
        """
        Crawl a single page.

        Args:
            url: URL to crawl

        Returns:
            CrawlResult from Crawl4AI
        """
        logger.info(f"Starting crawl of {url}")

        try:
            async with AsyncWebCrawler(config=self.browser_config) as crawler:
                result = await crawler.arun(url=url, config=self.crawler_config)

                if result.success:
                    self.metrics.add_success(len(result.markdown))
                    logger.info(
                        f"Successfully crawled {url} - {len(result.markdown)} chars"
                    )
                else:
                    error_msg = f"Failed to crawl {url}: {result.error_message}"
                    self.metrics.add_error(error_msg)
                    logger.error(error_msg)

                return result

        except Exception as e:
            error_msg = f"Exception crawling {url}: {str(e)}"
            self.metrics.add_error(error_msg)
            logger.error(error_msg)
            raise

    async def crawl_and_store(self, url: str) -> List[CrawlChunk]:
        """
        Crawl a page and store the content as chunks.

        Args:
            url: URL to crawl

        Returns:
            List of stored chunks
        """
        result = await self.crawl_single_page(url)

        if not result.success:
            return []

        # Extract title from metadata or HTML
        title = ""
        if result.metadata and "title" in result.metadata:
            title = result.metadata["title"]

        # Chunk the content
        chunks = self.chunker.chunk_content(
            content=result.markdown, url=url, title=title
        )

        # Store chunks
        self.storage.store_chunks(chunks)

        logger.info(f"Stored {len(chunks)} chunks for {url}")
        return chunks

    async def crawl_multiple_pages(
        self, urls: List[str]
    ) -> Dict[str, List[CrawlChunk]]:
        """
        Crawl multiple pages concurrently.

        Args:
            urls: List of URLs to crawl

        Returns:
            Dictionary mapping URLs to their chunks
        """
        logger.info(f"Starting concurrent crawl of {len(urls)} URLs")

        # Create tasks for concurrent crawling
        tasks = [self.crawl_and_store(url) for url in urls]

        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        url_chunks = {}
        for url, result in zip(urls, results):
            if isinstance(result, Exception):
                logger.error(f"Exception crawling {url}: {result}")
                url_chunks[url] = []
            else:
                url_chunks[url] = result

        return url_chunks

    def get_metrics(self) -> CrawlMetrics:
        """
        Get current crawling metrics.

        Returns:
            Current metrics
        """
        return self.metrics

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics.

        Returns:
            Storage statistics
        """
        return self.storage.get_stats()

    def clear_storage(self) -> None:
        """Clear all stored content."""
        self.storage.clear()
        logger.info("Cleared all stored content")

    def reset_metrics(self) -> None:
        """Reset crawling metrics."""
        self.metrics = CrawlMetrics()
        logger.info("Reset crawling metrics")


# Convenience function for quick crawling
async def quick_crawl(url: str, config: Optional[CrawlingConfig] = None) -> CrawlResult:
    """
    Quick crawl function for simple use cases.

    Args:
        url: URL to crawl
        config: Optional configuration (uses defaults if None)

    Returns:
        CrawlResult from Crawl4AI
    """
    if config is None:
        config = CrawlingConfig()

    crawler = Crawl4AICrawler(config)
    return await crawler.crawl_single_page(url)
