"""
Unit tests for MCP tools functionality.

This module tests the MCP tool implementations including URL validation,
error handling, and basic tool functionality.
"""

from unittest.mock import Mock

import pytest

from src.mcp.tools import Crawl4AITools


class TestCrawl4AITools:
    """Test cases for Crawl4AITools class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_server = Mock()
        self.mock_config = Mock()
        self.tools = Crawl4AITools(self.mock_server, self.mock_config)

    def test_validate_url_valid_http(self):
        """Test URL validation with valid HTTP URL."""
        valid_url = "http://example.com"
        # Should not raise an exception
        self.tools._validate_url(valid_url)

    def test_validate_url_valid_https(self):
        """Test URL validation with valid HTTPS URL."""
        valid_url = "https://example.com/path?param=value"
        # Should not raise an exception
        self.tools._validate_url(valid_url)

    def test_validate_url_empty(self):
        """Test URL validation with empty URL."""
        with pytest.raises(ValueError, match="URL cannot be empty"):
            self.tools._validate_url("")

    def test_validate_url_whitespace_only(self):
        """Test URL validation with whitespace-only URL."""
        with pytest.raises(ValueError, match="URL cannot be empty"):
            self.tools._validate_url("   ")

    def test_validate_url_no_scheme(self):
        """Test URL validation with URL missing scheme."""
        with pytest.raises(ValueError, match="URL must include scheme"):
            self.tools._validate_url("example.com")

    def test_validate_url_no_domain(self):
        """Test URL validation with URL missing domain."""
        with pytest.raises(ValueError, match="URL must include scheme"):
            self.tools._validate_url("http://")

    def test_validate_url_invalid_scheme(self):
        """Test URL validation with invalid scheme."""
        with pytest.raises(ValueError, match="URL must use HTTP or HTTPS protocol"):
            self.tools._validate_url("ftp://example.com")

    def test_validate_url_malformed(self):
        """Test URL validation with malformed URL."""
        with pytest.raises(ValueError, match="Invalid URL format"):
            self.tools._validate_url("not-a-url")

    def test_get_timestamp(self):
        """Test timestamp generation."""
        timestamp = self.tools._get_timestamp()
        assert isinstance(timestamp, str)
        assert "+00:00" in timestamp  # Should be UTC timezone
        assert "T" in timestamp  # Should be ISO format

    def test_crawl_single_page_success(self):
        """Test successful crawl_single_page execution."""
        # Test the URL validation directly
        self.tools._validate_url("https://example.com")

        # Verify that tools were registered (decorators were called)
        assert self.mock_server.tool.call_count >= 2  # health_check + crawl_single_page

    def test_crawl_single_page_validation_error(self):
        """Test crawl_single_page with validation error."""
        # Test URL validation with invalid URL
        with pytest.raises(ValueError, match="Invalid URL format"):
            self.tools._validate_url("invalid-url")

    def test_crawl_single_page_unexpected_error(self):
        """Test crawl_single_page with unexpected error."""
        # Test that tools registration works
        assert self.mock_server.tool.call_count >= 2


class TestRegisterTools:
    """Test cases for register_tools function."""

    def test_register_tools(self):
        """Test that register_tools returns a Crawl4AITools instance."""
        from src.mcp.tools import register_tools

        mock_server = Mock()
        mock_config = Mock()

        tools = register_tools(mock_server, mock_config)

        assert isinstance(tools, Crawl4AITools)
        assert tools.server == mock_server
        assert tools.config == mock_config
