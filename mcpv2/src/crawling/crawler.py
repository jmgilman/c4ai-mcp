"""
Basic crawling infrastructure for Crawl4AI MCP Server.

This module provides the core crawling functionality including:
- AsyncWebCrawler integration
- Content extraction and processing
- Basic chunking functionality
- In-memory content storage for MVP
- Performance metrics and logging
"""
# mypy: disable-error-code=unreachable

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import psutil
from crawl4ai import (  # type: ignore
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    CrawlResult,
    DefaultMarkdownGenerator,
    PruningContentFilter,
)

# Import optional components with fallbacks
try:
    from crawl4ai import MemoryAdaptiveDispatcher
except ImportError:
    MemoryAdaptiveDispatcher = None

try:
    from crawl4ai import RateLimiter
except ImportError:
    RateLimiter = None

from src.config import CrawlingConfig
from src.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class CrawlMetrics:
    """Metrics for crawling operations."""

    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime | None = None
    pages_crawled: int = 0
    total_content_length: int = 0
    success_count: int = 0
    error_count: int = 0
    errors: list[str] = field(default_factory=list)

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
    metadata: dict[str, Any] = field(default_factory=dict)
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
    ) -> list[CrawlChunk]:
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

    def __init__(self) -> None:
        """Initialize the storage."""
        self._chunks: list[CrawlChunk] = []
        self._urls: dict[str, list[CrawlChunk]] = {}

    def store_chunks(self, chunks: list[CrawlChunk]) -> None:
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

    def get_chunks_by_url(self, url: str) -> list[CrawlChunk]:
        """
        Get all chunks for a specific URL.

        Args:
            url: The URL to search for

        Returns:
            List of chunks for the URL
        """
        return self._urls.get(url, [])

    def get_all_chunks(self) -> list[CrawlChunk]:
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

    def get_stats(self) -> dict[str, Any]:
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
        self._active_crawlers: set[Any] = set()
        self._memory_monitor_task = None

        # Configure browser settings with new parameters
        self.browser_config = BrowserConfig(
            headless=config.headless,
            verbose=config.verbose,
            java_script_enabled=config.javascript_enabled,
            browser_type=config.browser_type,
            user_agent=config.user_agent,
        )

        # Add rate limiter for better error handling (graceful fallback if not available)
        if RateLimiter is not None:
            try:
                self.rate_limiter = RateLimiter(
                    delay=config.retry_delay,
                    max_delay=60.0,
                    backoff_factor=2.0,
                )
            except (TypeError, AttributeError) as e:
                logger.warning(f"RateLimiter not available or incompatible: {e}")
                self.rate_limiter = None
        else:
            logger.info("RateLimiter not available in this crawl4ai version")
            self.rate_limiter = None

        # Configure crawler settings with enhanced options
        threshold_type = "dynamic" if config.dynamic_threshold else "fixed"

        # Create markdown generator with fallback for older versions
        try:
            markdown_generator = DefaultMarkdownGenerator(
                content_filter=PruningContentFilter(
                    threshold=config.content_threshold,
                    threshold_type=threshold_type,
                    min_word_threshold=config.min_word_threshold,
                ),
                citation_links=config.citation_links,
            )
        except TypeError:
            # Fallback for older crawl4ai versions without citation_links
            logger.info("Using fallback DefaultMarkdownGenerator (citation_links not supported)")
            markdown_generator = DefaultMarkdownGenerator(
                content_filter=PruningContentFilter(
                    threshold=config.content_threshold,
                    threshold_type=threshold_type,
                    min_word_threshold=config.min_word_threshold,
                )
            )

        self.crawler_config = CrawlerRunConfig(
            cache_mode=CacheMode.ENABLED if config.use_cache else CacheMode.BYPASS,
            word_count_threshold=config.word_count_threshold,
            excluded_tags=config.excluded_tags,
            remove_overlay_elements=config.remove_overlays,
            page_timeout=config.page_timeout_ms,
            delay_before_return_html=2.0,
            markdown_generator=markdown_generator,
        )

        # Log initialization info
        logger.info("Initialized Crawl4AICrawler with enhanced features")
        logger.info(f"Memory threshold: {config.memory_threshold}")
        logger.info(f"Adaptive crawling: {config.enable_adaptive_crawling}")
        logger.info(f"Max retries: {config.max_retries}")
        logger.info(f"Browser type: {config.browser_type}")

    async def crawl_single_page(self, url: str) -> CrawlResult:
        """
        Crawl a single page with enhanced error handling.

        Args:
            url: URL to crawl

        Returns:
            CrawlResult from Crawl4AI
        """
        return await self.crawl_single_page_with_retry(url, self.config.max_retries)

    async def crawl_single_page_with_retry(self, url: str, max_retries: int = 3) -> CrawlResult:
        """
        Crawl with exponential backoff retry logic.

        Args:
            url: URL to crawl
            max_retries: Maximum number of retry attempts

        Returns:
            CrawlResult from Crawl4AI
        """
        logger.info(f"Starting crawl of {url}")
        last_exception = None

        for attempt in range(max_retries + 1):
            try:
                if attempt > 0:
                    delay = min(2 ** attempt * self.config.retry_delay, 30)
                    logger.info(f"Retrying {url} after {delay}s delay (attempt {attempt + 1})")
                    await asyncio.sleep(delay)

                async with AsyncWebCrawler(config=self.browser_config) as crawler:
                    result = await crawler.arun(url=url, config=self.crawler_config)

                    if result.success:
                        self.metrics.add_success(len(result.markdown))
                        logger.info(f"Successfully crawled {url} - {len(result.markdown)} chars")
                        return result
                    else:
                        if self._should_retry(result):
                            continue
                        else:
                            error_msg = f"Failed to crawl {url}: {result.error_message}"
                            self.metrics.add_error(error_msg)
                            logger.error(error_msg)
                            return result

            except Exception as e:
                last_exception = e
                logger.warning(f"Exception on attempt {attempt + 1} for {url}: {str(e)}")

        error_msg = f"All retries exhausted for {url}: {str(last_exception)}"
        self.metrics.add_error(error_msg)
        logger.error(error_msg)
        raise last_exception or Exception("All retries exhausted")

    def _should_retry(self, result: CrawlResult) -> bool:
        """
        Determine if a failed result should be retried.

        Args:
            result: CrawlResult to check

        Returns:
            True if should retry, False otherwise
        """
        if not result.error_message:
            return False

        retry_indicators = [
            "timeout", "rate limit", "temporarily", "503", "502", "504",
            "connection", "network", "dns", "refused"
        ]

        error_lower = result.error_message.lower()
        return any(indicator in error_lower for indicator in retry_indicators)

    async def crawl_and_store(self, url: str) -> list[CrawlChunk]:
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
        self, urls: list[str]
    ) -> dict[str, list[CrawlChunk]]:
        """
        Crawl multiple pages with memory-adaptive concurrency.

        Args:
            urls: List of URLs to crawl

        Returns:
            Dictionary mapping URLs to their chunks
        """
        if self.config.enable_adaptive_crawling:
            return await self.crawl_multiple_pages_adaptive(urls)
        else:
            return await self.crawl_multiple_pages_basic(urls)

    async def crawl_multiple_pages_adaptive(
        self, urls: list[str]
    ) -> dict[str, list[CrawlChunk]]:
        """
        Enhanced concurrent crawling with memory management.

        Args:
            urls: List of URLs to crawl

        Returns:
            Dictionary mapping URLs to their chunks
        """
        logger.info(f"Starting memory-adaptive crawl of {len(urls)} URLs")

        try:
            # Try to use memory-adaptive dispatcher if available
            dispatcher = None
            if MemoryAdaptiveDispatcher is not None:
                try:
                    dispatcher = MemoryAdaptiveDispatcher(
                        max_session_permit=min(self.config.max_concurrent_crawls, 20),
                        memory_threshold=self.config.memory_threshold,
                    )
                    logger.info("Using MemoryAdaptiveDispatcher for crawling")
                except (TypeError, AttributeError) as e:
                    logger.warning(f"MemoryAdaptiveDispatcher not available or incompatible: {e}")
                    dispatcher = None
            else:
                logger.info("MemoryAdaptiveDispatcher not available in this crawl4ai version")

            # Configure for streaming results if available
            stream_config = self.crawler_config

            url_chunks: dict[str, list[CrawlChunk]] = {}

            # Monitor memory usage manually if dispatcher not available
            if dispatcher is None:
                memory_percent = psutil.virtual_memory().percent
                if memory_percent > self.config.memory_threshold * 100:
                    logger.warning(f"High memory usage: {memory_percent}%")
                    await self._cleanup_resources()

            async with AsyncWebCrawler(config=self.browser_config) as crawler:
                # Process URLs with memory monitoring
                for url in urls:
                    try:
                        result = await crawler.arun(url=url, config=stream_config)

                        if result.success:
                            title = ""
                            if result.metadata and "title" in result.metadata:
                                title = result.metadata["title"]

                            chunks = self.chunker.chunk_content(
                                content=result.markdown,
                                url=url,
                                title=title
                            )
                            self.storage.store_chunks(chunks)
                            url_chunks[url] = chunks
                            self.metrics.add_success(len(result.markdown))
                        else:
                            error_msg = f"Failed to crawl {url}: {result.error_message}"
                            self.metrics.add_error(error_msg)
                            logger.error(error_msg)
                            url_chunks[url] = []

                    except Exception as e:
                        error_msg = f"Exception crawling {url}: {str(e)}"
                        self.metrics.add_error(error_msg)
                        logger.error(error_msg)
                        url_chunks[url] = []

            return url_chunks

        except Exception as e:
            logger.error(f"Memory-adaptive crawling failed, falling back to basic: {e}")
            return await self.crawl_multiple_pages_basic(urls)

    async def crawl_multiple_pages_basic(
        self, urls: list[str]
    ) -> dict[str, list[CrawlChunk]]:
        """
        Basic concurrent crawling (fallback method).

        Args:
            urls: List of URLs to crawl

        Returns:
            Dictionary mapping URLs to their chunks
        """
        logger.info(f"Starting basic concurrent crawl of {len(urls)} URLs")

        # Create tasks for concurrent crawling
        tasks = [self.crawl_and_store(url) for url in urls]

        # Execute all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        url_chunks: dict[str, list[CrawlChunk]] = {}
        for url, result in zip(urls, results, strict=False):
            if isinstance(result, Exception):
                logger.error(f"Exception crawling {url}: {result}")
                url_chunks[url] = []
            else:
                url_chunks[url] = result  # type: ignore[assignment]

        return url_chunks

    def get_metrics(self) -> CrawlMetrics:
        """
        Get current crawling metrics.

        Returns:
            Current metrics
        """
        return self.metrics

    def get_storage_stats(self) -> dict[str, Any]:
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

    async def __aenter__(self) -> "Crawl4AICrawler":
        """Async context manager entry."""
        self._memory_monitor_task = asyncio.create_task(self._monitor_memory())  # type: ignore
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit with cleanup."""
        if self._memory_monitor_task:
            self._memory_monitor_task.cancel()
            try:
                await self._memory_monitor_task
            except asyncio.CancelledError:
                pass

        # Force cleanup of any remaining crawler instances
        await self._cleanup_resources()

    async def _monitor_memory(self) -> None:
        """Monitor memory usage and trigger cleanup if needed."""
        while True:
            try:
                memory_percent = psutil.virtual_memory().percent
                if memory_percent > 85:  # High memory usage threshold
                    logger.warning(f"High memory usage: {memory_percent}%")
                    await self._cleanup_resources()

                await asyncio.sleep(30)  # Check every 30 seconds
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Memory monitoring error: {e}")
                await asyncio.sleep(60)  # Longer delay on error

    async def _cleanup_resources(self) -> None:
        """Clean up crawler resources."""
        # Clear storage if it gets too large
        stats = self.storage.get_stats()
        if stats["total_chunks"] > 10000:  # Arbitrary threshold
            logger.info("Clearing storage due to high chunk count")
            old_count = stats["total_chunks"]
            self.storage.clear()
            new_stats = self.storage.get_stats()
            logger.info(f"Cleared {old_count} chunks, now have {new_stats['total_chunks']}")

    def get_memory_info(self) -> dict[str, Any]:
        """Get current memory usage information."""
        try:
            memory = psutil.virtual_memory()
            return {
                "memory_percent": memory.percent,
                "memory_available_gb": memory.available / (1024**3),
                "memory_used_gb": memory.used / (1024**3),
                "memory_total_gb": memory.total / (1024**3),
            }
        except Exception as e:
            logger.error(f"Failed to get memory info: {e}")
            return {}


    async def start_monitoring(self) -> None:
        """Start memory monitoring without entering context manager."""
        if not self._memory_monitor_task:
            self._memory_monitor_task = asyncio.create_task(self._monitor_memory())  # type: ignore
            logger.info("Started memory monitoring")

    async def stop_monitoring(self) -> None:
        """Stop memory monitoring."""
        if self._memory_monitor_task:
            self._memory_monitor_task.cancel()
            try:
                await self._memory_monitor_task
            except asyncio.CancelledError:
                pass
            self._memory_monitor_task = None
            logger.info("Stopped memory monitoring")

    def get_enhanced_stats(self) -> dict[str, Any]:
        """Get comprehensive crawler statistics."""
        base_stats = self.get_storage_stats()
        memory_info = self.get_memory_info()
        metrics = self.get_metrics()

        return {
            **base_stats,
            **memory_info,
            "metrics": {
                "success_rate": metrics.success_rate,
                "pages_crawled": metrics.pages_crawled,
                "total_content_length": metrics.total_content_length,
                "error_count": metrics.error_count,
                "duration": metrics.duration,
            },
            "config": {
                "adaptive_crawling": self.config.enable_adaptive_crawling,
                "memory_threshold": self.config.memory_threshold,
                "max_concurrent": self.config.max_concurrent_crawls,
                "browser_type": self.config.browser_type,
            }
        }


# Convenience function for quick crawling
async def quick_crawl(url: str, config: CrawlingConfig | None = None) -> CrawlResult:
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


# Enhanced convenience function for managed crawling
async def managed_crawl(urls: list[str], config: CrawlingConfig | None = None) -> dict[str, list[CrawlChunk]]:
    """
    Managed crawling with automatic resource cleanup.

    Args:
        urls: List of URLs to crawl
        config: Optional configuration (uses defaults if None)

    Returns:
        Dictionary mapping URLs to their chunks
    """
    if config is None:
        config = CrawlingConfig()

    async with Crawl4AICrawler(config) as crawler:
        return await crawler.crawl_multiple_pages(urls)
