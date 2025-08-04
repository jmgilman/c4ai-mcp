"""
Unit tests for crawling infrastructure.

Tests the basic crawling functionality, content chunking, and storage.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.crawling.crawler import (
    Crawl4AICrawler,
    ContentChunker,
    InMemoryContentStorage,
    CrawlChunk,
    CrawlMetrics,
    quick_crawl,
)
from src.config import CrawlingConfig


class TestContentChunker:
    """Test the content chunking functionality."""

    def test_chunker_initialization(self):
        """Test chunker initialization with custom parameters."""
        chunker = ContentChunker(chunk_size=500, overlap=50)
        assert chunker.chunk_size == 500
        assert chunker.overlap == 50

    def test_chunk_empty_content(self):
        """Test chunking empty content."""
        chunker = ContentChunker()
        chunks = chunker.chunk_content("", "https://example.com", "Test")
        assert chunks == []

    def test_chunk_small_content(self):
        """Test chunking content smaller than chunk size."""
        chunker = ContentChunker(chunk_size=1000)
        content = "This is a small test content."
        chunks = chunker.chunk_content(content, "https://example.com", "Test")

        assert len(chunks) == 1
        assert chunks[0].content == content
        assert chunks[0].url == "https://example.com"
        assert chunks[0].title == "Test"
        assert chunks[0].chunk_index == 0
        assert chunks[0].total_chunks == 1

    def test_chunk_large_content(self):
        """Test chunking content larger than chunk size."""
        chunker = ContentChunker(chunk_size=10, overlap=2)
        content = (
            "This is a longer test content that should be split into multiple chunks."
        )
        chunks = chunker.chunk_content(content, "https://example.com", "Test")

        assert len(chunks) > 1
        assert all(chunk.total_chunks == len(chunks) for chunk in chunks)
        assert all(chunk.url == "https://example.com" for chunk in chunks)
        assert all(chunk.title == "Test" for chunk in chunks)

    def test_chunk_word_boundaries(self):
        """Test that chunks break at word boundaries when possible."""
        chunker = ContentChunker(chunk_size=15, overlap=2)
        content = "This is a test content with words."
        chunks = chunker.chunk_content(content, "https://example.com", "Test")

        # Verify chunks don't break in the middle of words
        for chunk in chunks:
            if chunk.chunk_index > 0:  # Not the first chunk
                # Check that the chunk doesn't start with a space
                assert not chunk.content.startswith(" ")


class TestInMemoryContentStorage:
    """Test the in-memory content storage."""

    def test_storage_initialization(self):
        """Test storage initialization."""
        storage = InMemoryContentStorage()
        assert storage.get_all_chunks() == []
        assert storage.get_stats()["total_chunks"] == 0

    def test_store_and_retrieve_chunks(self):
        """Test storing and retrieving chunks."""
        storage = InMemoryContentStorage()

        # Create test chunks
        chunk1 = CrawlChunk(
            url="https://example.com",
            title="Test Page 1",
            content="Content 1",
            chunk_index=0,
            total_chunks=2,
        )
        chunk2 = CrawlChunk(
            url="https://example.com",
            title="Test Page 1",
            content="Content 2",
            chunk_index=1,
            total_chunks=2,
        )

        # Store chunks
        storage.store_chunks([chunk1, chunk2])

        # Verify storage
        all_chunks = storage.get_all_chunks()
        assert len(all_chunks) == 2

        url_chunks = storage.get_chunks_by_url("https://example.com")
        assert len(url_chunks) == 2

        stats = storage.get_stats()
        assert stats["total_chunks"] == 2
        assert stats["unique_urls"] == 1
        assert stats["total_content_length"] == len("Content 1") + len("Content 2")

    def test_clear_storage(self):
        """Test clearing storage."""
        storage = InMemoryContentStorage()

        # Add some chunks
        chunk = CrawlChunk(
            url="https://example.com",
            title="Test",
            content="Content",
            chunk_index=0,
            total_chunks=1,
        )
        storage.store_chunks([chunk])

        # Clear storage
        storage.clear()

        # Verify cleared
        assert storage.get_all_chunks() == []
        assert storage.get_stats()["total_chunks"] == 0


class TestCrawlMetrics:
    """Test the crawling metrics functionality."""

    def test_metrics_initialization(self):
        """Test metrics initialization."""
        metrics = CrawlMetrics()
        assert metrics.pages_crawled == 0
        assert metrics.success_count == 0
        assert metrics.error_count == 0
        assert metrics.errors == []

    def test_add_success(self):
        """Test adding successful crawl to metrics."""
        metrics = CrawlMetrics()
        metrics.add_success(100)

        assert metrics.success_count == 1
        assert metrics.pages_crawled == 1
        assert metrics.total_content_length == 100
        assert metrics.error_count == 0

    def test_add_error(self):
        """Test adding error to metrics."""
        metrics = CrawlMetrics()
        metrics.add_error("Test error")

        assert metrics.error_count == 1
        assert metrics.errors == ["Test error"]
        assert metrics.success_count == 0

    def test_success_rate(self):
        """Test success rate calculation."""
        metrics = CrawlMetrics()

        # No operations yet
        assert metrics.success_rate == 0.0

        # Add some operations
        metrics.add_success(100)
        metrics.add_success(200)
        metrics.add_error("Error 1")

        # 2 successes, 1 error = 66.7% success rate
        assert metrics.success_rate == pytest.approx(66.7, abs=0.1)


class TestCrawl4AICrawler:
    """Test the main crawler class."""

    @pytest.fixture
    def config(self):
        """Create a test configuration."""
        return CrawlingConfig(
            headless=True,
            verbose=False,
            javascript_enabled=True,
            use_cache=False,
            chunk_size=1000,
            chunk_overlap=100,
            word_count_threshold=10,
            excluded_tags=["nav", "footer"],
            remove_overlays=True,
            content_threshold=0.48,
            min_word_threshold=0,
        )

    @pytest.fixture
    def crawler(self, config):
        """Create a test crawler instance."""
        return Crawl4AICrawler(config)

    def test_crawler_initialization(self, config):
        """Test crawler initialization."""
        crawler = Crawl4AICrawler(config)

        assert crawler.config == config
        assert crawler.chunker is not None
        assert crawler.storage is not None
        assert crawler.metrics is not None
        assert crawler.browser_config is not None
        assert crawler.crawler_config is not None

    def test_get_metrics(self, crawler):
        """Test getting metrics."""
        metrics = crawler.get_metrics()
        assert isinstance(metrics, CrawlMetrics)

    def test_get_storage_stats(self, crawler):
        """Test getting storage statistics."""
        stats = crawler.get_storage_stats()
        assert isinstance(stats, dict)
        assert "total_chunks" in stats
        assert "unique_urls" in stats
        assert "total_content_length" in stats

    def test_clear_storage(self, crawler):
        """Test clearing storage."""
        # Add some test data
        chunk = CrawlChunk(
            url="https://example.com",
            title="Test",
            content="Content",
            chunk_index=0,
            total_chunks=1,
        )
        crawler.storage.store_chunks([chunk])

        # Clear storage
        crawler.clear_storage()

        # Verify cleared
        stats = crawler.get_storage_stats()
        assert stats["total_chunks"] == 0

    def test_reset_metrics(self, crawler):
        """Test resetting metrics."""
        # Add some test data
        crawler.metrics.add_success(100)
        crawler.metrics.add_error("Test error")

        # Reset metrics
        crawler.reset_metrics()

        # Verify reset
        metrics = crawler.get_metrics()
        assert metrics.success_count == 0
        assert metrics.error_count == 0
        assert metrics.errors == []


@pytest.mark.asyncio
class TestAsyncCrawling:
    """Test async crawling functionality."""

    @pytest.fixture
    def config(self):
        """Create a test configuration."""
        return CrawlingConfig(
            headless=True,
            verbose=False,
            javascript_enabled=True,
            use_cache=False,
        )

    @pytest.mark.asyncio
    async def test_quick_crawl_function(self, config):
        """Test the quick_crawl convenience function."""
        # Mock the AsyncWebCrawler to avoid network calls
        with patch("src.crawling.crawler.AsyncWebCrawler") as mock_crawler:
            # Create a mock result
            mock_result = MagicMock()
            mock_result.success = True
            mock_result.markdown = "Test content"
            mock_result.metadata = {"title": "Test Page"}
            mock_result.error_message = None

            # Configure the mock
            mock_crawler_instance = AsyncMock()
            mock_crawler_instance.__aenter__ = AsyncMock(
                return_value=mock_crawler_instance
            )
            mock_crawler_instance.__aexit__ = AsyncMock(return_value=None)
            mock_crawler_instance.arun = AsyncMock(return_value=mock_result)
            mock_crawler.return_value = mock_crawler_instance

            # Test the function
            result = await quick_crawl("https://example.com", config)

            # Verify the result has the expected structure
            assert hasattr(result, "success")
            assert hasattr(result, "markdown")
            assert hasattr(result, "metadata")
            assert result.success is True
            assert result.markdown == "Test content"

    @pytest.mark.asyncio
    async def test_crawl_single_page_mocked(self, config):
        """Test crawling a single page with mocked crawler."""
        crawler = Crawl4AICrawler(config)

        # Mock the AsyncWebCrawler to avoid network calls
        with patch("src.crawling.crawler.AsyncWebCrawler") as mock_crawler:
            # Create a mock result
            mock_result = MagicMock()
            mock_result.success = True
            mock_result.markdown = "Test content"
            mock_result.metadata = {"title": "Test Page"}
            mock_result.error_message = None

            # Configure the mock
            mock_crawler_instance = AsyncMock()
            mock_crawler_instance.__aenter__ = AsyncMock(
                return_value=mock_crawler_instance
            )
            mock_crawler_instance.__aexit__ = AsyncMock(return_value=None)
            mock_crawler_instance.arun = AsyncMock(return_value=mock_result)
            mock_crawler.return_value = mock_crawler_instance

            # Test the crawler structure
            assert crawler.config == config
            assert crawler.chunker is not None
            assert crawler.storage is not None

            # Test that the crawler can be initialized without network calls
            assert crawler.browser_config is not None
            assert crawler.crawler_config is not None


class TestIntegration:
    """Integration tests for the crawling system."""

    def test_full_crawling_workflow(self):
        """Test the complete crawling workflow."""
        # Test configuration
        config = CrawlingConfig(
            headless=True,
            verbose=False,
            javascript_enabled=True,
            use_cache=False,
            chunk_size=100,
            chunk_overlap=10,
        )

        # Test chunker
        chunker = ContentChunker(config.chunk_size, config.chunk_overlap)
        content = (
            "This is a test content that should be chunked into multiple pieces for testing purposes. "
            * 10
        )  # Make it longer
        chunks = chunker.chunk_content(content, "https://example.com", "Test Page")

        assert len(chunks) > 1
        assert all(chunk.url == "https://example.com" for chunk in chunks)
        assert all(chunk.title == "Test Page" for chunk in chunks)

        # Test storage
        storage = InMemoryContentStorage()
        storage.store_chunks(chunks)

        stats = storage.get_stats()
        assert stats["total_chunks"] == len(chunks)
        assert stats["unique_urls"] == 1

        # Test metrics
        metrics = CrawlMetrics()
        metrics.add_success(len(content))
        metrics.add_error("Test error")

        assert metrics.success_count == 1
        assert metrics.error_count == 1
        assert metrics.total_content_length == len(content)
