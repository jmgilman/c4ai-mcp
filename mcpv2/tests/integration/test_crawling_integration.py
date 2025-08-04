"""
Integration tests for crawling functionality.

These tests perform actual network calls to verify the crawling system works
with real websites. They should be run separately from unit tests.
"""

import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from src.config import CrawlingConfig
from src.crawling.crawler import Crawl4AICrawler, quick_crawl


@pytest.mark.integration
@pytest.mark.crawling
@pytest.mark.asyncio
class TestCrawlingIntegration:
    """Integration tests for crawling functionality."""

    @pytest.fixture
    def config(self):
        """Create a test configuration for integration tests."""
        return CrawlingConfig(
            headless=True,
            verbose=False,
            javascript_enabled=True,
            use_cache=False,
            chunk_size=1000,
            chunk_overlap=100,
            timeout_seconds=30,
        )

    @pytest.mark.asyncio
    async def test_crawl_wikipedia_page(self, config):
        """Test crawling a Wikipedia page with comprehensive content verification."""
        # Use a well-known, stable Wikipedia page
        url = "https://en.wikipedia.org/wiki/Python_(programming_language)"

        result = await quick_crawl(url, config)

        # Verify the result structure
        assert result.success is True
        assert len(result.markdown) > 0
        assert result.metadata is not None
        
        # Verify content quality - should contain expected Wikipedia page elements
        content_lower = result.markdown.lower()
        assert any(term in content_lower for term in ["python", "programming", "language"])
        
        # Verify the content is substantial (not just a minimal page)
        assert len(result.markdown) > 500, "Content should be substantial for a Wikipedia page"
        
        # Verify metadata contains expected fields
        assert isinstance(result.metadata, dict)
        # Wikipedia pages typically have titles
        if "title" in result.metadata:
            assert "python" in result.metadata["title"].lower() or "Python" in result.metadata["title"]

    @pytest.mark.asyncio
    async def test_crawl_httpbin(self, config):
        """Test crawling httpbin.org (a reliable test service)."""
        url = "https://httpbin.org/html"

        result = await quick_crawl(url, config)

        # Verify the result
        assert result.success is True
        assert len(result.markdown) > 0
        assert result.metadata is not None

    @pytest.mark.asyncio
    async def test_crawl_multiple_pages(self, config):
        """Test crawling multiple pages concurrently with detailed verification."""
        crawler = Crawl4AICrawler(config)

        # Use reliable test URLs
        urls = [
            "https://httpbin.org/html",
            "https://httpbin.org/json",
        ]

        url_chunks = await crawler.crawl_multiple_pages(urls)

        # Verify results structure
        assert len(url_chunks) == 2
        assert all(url in url_chunks for url in urls)

        # Check that at least one URL was successfully crawled
        successful_crawls = sum(1 for chunks in url_chunks.values() if chunks)
        assert successful_crawls > 0

        # Verify content quality for successful crawls
        for url, chunks in url_chunks.items():
            if chunks:  # If crawl was successful
                assert len(chunks) > 0
                # Verify all chunks have the same URL
                assert all(chunk.url == url for chunk in chunks)
                # Verify chunk indexing is correct
                assert all(0 <= chunk.chunk_index < len(chunks) for chunk in chunks)
                # Verify total_chunks is consistent
                assert all(chunk.total_chunks == len(chunks) for chunk in chunks)

        # Check metrics are meaningful
        metrics = crawler.get_metrics()
        assert metrics.pages_crawled > 0
        assert metrics.success_rate > 0
        assert 0 <= metrics.success_rate <= 100
        
        # Verify metrics consistency
        total_operations = metrics.success_count + metrics.error_count
        if total_operations > 0:
            expected_rate = (metrics.success_count / total_operations) * 100
            assert abs(metrics.success_rate - expected_rate) < 0.1

    @pytest.mark.asyncio
    async def test_crawl_and_store_functionality(self, config):
        """Test the complete crawl and store functionality."""
        crawler = Crawl4AICrawler(config)

        url = "https://httpbin.org/html"
        chunks = await crawler.crawl_and_store(url)

        # Verify chunks were created
        assert len(chunks) > 0

        # Verify storage
        storage_stats = crawler.get_storage_stats()
        assert storage_stats["total_chunks"] > 0
        assert storage_stats["unique_urls"] == 1

        # Verify chunk content
        for chunk in chunks:
            assert chunk.url == url
            assert len(chunk.content) > 0
            assert chunk.chunk_index >= 0
            assert chunk.total_chunks > 0

    @pytest.mark.asyncio
    async def test_error_handling(self, config):
        """Test error handling with invalid URLs."""
        crawler = Crawl4AICrawler(config)

        # Test with an invalid URL
        invalid_url = "https://invalid-domain-that-does-not-exist-12345.com"

        try:
            result = await crawler.crawl_single_page(invalid_url)
            # If it doesn't raise an exception, the result should indicate failure
            assert result.success is False
        except Exception as e:
            # It's also acceptable for the crawler to raise an exception
            assert "timeout" in str(e).lower() or "connection" in str(e).lower()

    @pytest.mark.asyncio
    async def test_metrics_collection(self, config):
        """Test that metrics are properly collected during crawling."""
        crawler = Crawl4AICrawler(config)

        # Reset metrics to start fresh
        crawler.reset_metrics()

        # Crawl a test page
        url = "https://httpbin.org/html"
        result = await crawler.crawl_single_page(url)

        # Check metrics
        metrics = crawler.get_metrics()
        assert metrics.pages_crawled > 0
        assert metrics.total_content_length > 0

        if result.success:
            assert metrics.success_count > 0
        else:
            assert metrics.error_count > 0

    @pytest.mark.asyncio
    async def test_content_chunking(self, config):
        """Test that content is properly chunked during crawling."""
        crawler = Crawl4AICrawler(config)

        # Use a URL that should have substantial content
        url = "https://en.wikipedia.org/wiki/Computer_science"
        chunks = await crawler.crawl_and_store(url)

        # Verify chunks were created
        assert len(chunks) > 0

        # Verify chunk properties
        for chunk in chunks:
            assert chunk.url == url
            assert len(chunk.content) > 0
            assert chunk.chunk_index >= 0
            assert chunk.total_chunks == len(chunks)
            assert chunk.metadata is not None

    @pytest.mark.asyncio
    async def test_storage_operations(self, config):
        """Test storage operations with real crawled data."""
        crawler = Crawl4AICrawler(config)

        # Clear storage to start fresh
        crawler.clear_storage()
        initial_stats = crawler.get_storage_stats()
        assert initial_stats["total_chunks"] == 0

        # Crawl and store some content
        url = "https://httpbin.org/html"
        chunks = await crawler.crawl_and_store(url)

        # Verify storage was updated
        updated_stats = crawler.get_storage_stats()
        assert updated_stats["total_chunks"] > 0
        assert updated_stats["unique_urls"] == 1

        # Test retrieving chunks by URL
        stored_chunks = crawler.storage.get_chunks_by_url(url)
        assert len(stored_chunks) == len(chunks)

        # Clear storage again
        crawler.clear_storage()
        final_stats = crawler.get_storage_stats()
        assert final_stats["total_chunks"] == 0


# Mark all tests in this file as integration tests
pytestmark = pytest.mark.integration
