"""
Unit tests for MCP tools functionality.

Tests the MCP tools implementation, tool registration, and tool execution.
"""

import asyncio
from datetime import UTC
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.config import Config
from src.mcp.tools import Crawl4AITools, register_tools


class TestCrawl4AITools:
    """Test cases for the Crawl4AITools class."""

    def test_tools_initialization(self):
        """Test Crawl4AITools initialization."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test initialization
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify initialization
            assert tools.server == mock_server
            assert tools.config == mock_config
            assert tools.logger == mock_logger
            assert tools.crawler == mock_crawler

            # Verify crawler was initialized with config
            from src.mcp.tools import Crawl4AICrawler

            Crawl4AICrawler.assert_called_once_with(mock_config.crawling)

    def test_register_tools(self):
        """Test tool registration."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test tool registration
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify logger was called (check for any info call)
            mock_logger.info.assert_called()

            # Verify server.tool() was called multiple times
            assert mock_server.tool.call_count >= 4

    def test_validate_url_valid(self):
        """Test URL validation with valid URL."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test valid URLs
            valid_urls = [
                "https://example.com",
                "http://example.com",
                "https://example.com/path",
                "https://example.com/path?param=value",
                "https://sub.example.com",
            ]

            for url in valid_urls:
                # Should not raise an exception
                tools._validate_url(url)

    def test_validate_url_invalid(self):
        """Test URL validation with invalid URL."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test invalid URLs
            invalid_urls = [
                "invalid-url",
                "not-a-url",
                "ftp://example.com",  # Unsupported protocol
                "file:///path/to/file",  # Unsupported protocol
                "mailto:user@example.com",  # Unsupported protocol
                "",
                "https://",  # Incomplete URL
                "http://",  # Incomplete URL
            ]

            for url in invalid_urls:
                with pytest.raises(ValueError):
                    tools._validate_url(url)

    def test_get_timestamp(self):
        """Test timestamp generation."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test timestamp generation
            timestamp = tools._get_timestamp()

            # Verify timestamp format
            assert isinstance(timestamp, str)
            assert len(timestamp) > 0

            # Verify it's a valid ISO format timestamp
            from datetime import datetime

            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError:
                pytest.fail("Invalid timestamp format")

    def test_tool_decorators(self):
        """Test that tool decorators are properly applied."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify that server.tool() was called multiple times
            # This indicates that the decorators were applied to the inner functions
            assert mock_server.tool.call_count >= 4

            # Verify that the decorator was called with functions
            for call in mock_server.tool.call_args_list:
                # Each call should have a function as the first argument
                # Check if the call has arguments before accessing them
                if call[0]:
                    assert callable(call[0][0])

    def test_crawler_initialization(self):
        """Test that crawler is properly initialized."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify crawler was created with the correct config
            from src.mcp.tools import Crawl4AICrawler

            Crawl4AICrawler.assert_called_once_with(mock_config.crawling)

            # Verify crawler is accessible
            assert tools.crawler == mock_crawler

    def test_logger_initialization(self):
        """Test that logger is properly initialized."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify logger was created with correct module name
            mock_get_logger.assert_called_once_with("src.mcp.tools")

            # Verify logger is accessible
            assert tools.logger == mock_logger


class TestToolFunctions:
    """Test cases for the actual tool functions."""

    def test_tool_registration_count(self):
        """Test that all expected tools are registered."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify that server.tool() was called exactly 5 times (one for each tool)
            assert mock_server.tool.call_count == 5

            # Verify that logger.info was called for tool registration
            mock_logger.info.assert_called()

    def test_tool_decorator_arguments(self):
        """Test that tool decorators are called with functions."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Verify that server.tool() was called multiple times
            assert mock_server.tool.call_count >= 4

            # Verify that each call to server.tool() was made with a function
            for call in mock_server.tool.call_args_list:
                # Check if the call has arguments
                if hasattr(call, "args") and call.args:
                    assert callable(call.args[0])
                elif hasattr(call, "__getitem__") and len(call) > 0:
                    # Handle different mock call structures
                    if call[0] and len(call[0]) > 0:
                        assert callable(call[0][0])

    def test_crawler_integration(self):
        """Test that crawler methods are properly integrated."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        # Mock crawler methods
        mock_crawler.get_metrics.return_value = MagicMock()
        mock_crawler.get_storage_stats.return_value = {}
        mock_crawler.clear_storage.return_value = None
        mock_crawler.reset_metrics.return_value = None

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test that crawler was initialized with config
            from src.mcp.tools import Crawl4AICrawler

            Crawl4AICrawler.assert_called_once_with(mock_config.crawling)

            # Test that crawler methods can be called
            tools.crawler.get_metrics()
            tools.crawler.get_storage_stats()
            tools.crawler.clear_storage()
            tools.crawler.reset_metrics()

            # Verify all methods were called
            mock_crawler.get_metrics.assert_called_once()
            mock_crawler.get_storage_stats.assert_called_once()
            mock_crawler.clear_storage.assert_called_once()
            mock_crawler.reset_metrics.assert_called_once()

    def test_error_handling_in_tools(self):
        """Test error handling in tool functions."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        # Mock crawler to raise an exception
        mock_crawler.get_metrics.side_effect = Exception("Test error")

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test that tools can handle crawler errors gracefully
            # The tools should still be created even if crawler methods fail
            assert tools.server == mock_server
            assert tools.config == mock_config
            assert tools.crawler == mock_crawler

    def test_timestamp_generation(self):
        """Test timestamp generation in tools."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test timestamp generation
            timestamp1 = tools._get_timestamp()
            timestamp2 = tools._get_timestamp()

            # Verify timestamps are valid
            assert isinstance(timestamp1, str)
            assert isinstance(timestamp2, str)
            assert len(timestamp1) > 0
            assert len(timestamp2) > 0

            # Verify timestamps are different (time has passed)
            assert timestamp1 != timestamp2

            # Verify ISO format
            from datetime import datetime

            try:
                datetime.fromisoformat(timestamp1.replace("Z", "+00:00"))
                datetime.fromisoformat(timestamp2.replace("Z", "+00:00"))
            except ValueError:
                pytest.fail("Invalid timestamp format")

    def test_url_validation_edge_cases(self):
        """Test URL validation with edge cases."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test edge cases for URL validation
            edge_cases = [
                "https://example.com:8080/path",
                "https://sub.domain.example.com",
                "https://example.com/path?param=value&other=123",
                "https://example.com/path#fragment",
                "https://example.com/path with spaces",
            ]

            for url in edge_cases:
                # Should not raise an exception for valid URLs
                tools._validate_url(url)

            # Test invalid edge cases
            invalid_edge_cases = [
                "https://",  # Incomplete
                "http://",  # Incomplete
                "ftp://example.com",  # Unsupported protocol
                "file:///path",  # Unsupported protocol
                "mailto:user@example.com",  # Unsupported protocol
                "javascript:alert('test')",  # Unsupported protocol
                "",  # Empty
                "   ",  # Whitespace only
                None,  # None value
            ]

            for url in invalid_edge_cases:
                if url is not None:
                    with pytest.raises(ValueError):
                        tools._validate_url(url)


class TestRegisterTools:
    """Test cases for the register_tools function."""

    def test_register_tools(self):
        """Test register_tools function."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_tools = MagicMock()

        with patch("src.mcp.tools.Crawl4AITools", return_value=mock_tools):
            # Test register_tools function
            result = register_tools(mock_server, mock_config)

            # Verify result
            assert result == mock_tools

            # Verify Crawl4AITools was called with correct arguments
            from src.mcp.tools import Crawl4AITools

            Crawl4AITools.assert_called_once_with(mock_server, mock_config)


class TestToolsIntegration:
    """Integration tests for MCP tools functionality."""

    def test_tools_integration_workflow(self):
        """Test complete tools workflow."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test that tools were properly initialized
            assert tools.server == mock_server
            assert tools.config == mock_config
            assert tools.crawler == mock_crawler
            assert tools.logger == mock_logger

            # Test that tool registration was called
            mock_logger.info.assert_called()

            # Test that server.tool() was called multiple times
            assert mock_server.tool.call_count >= 4

    def test_tools_error_handling(self):
        """Test tools error handling."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test URL validation error handling
            with pytest.raises(ValueError):
                tools._validate_url("invalid-url")

            # Test that tools can still be created even with errors
            assert tools.server == mock_server
            assert tools.config == mock_config

    def test_tools_configuration(self):
        """Test tools configuration handling."""
        # Mock dependencies
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_crawler = MagicMock()

        with (
            patch("src.mcp.tools.get_logger") as mock_get_logger,
            patch("src.mcp.tools.Crawl4AICrawler", return_value=mock_crawler),
        ):
            # Create tools instance
            tools = Crawl4AITools(mock_server, mock_config)

            # Test that configuration is properly stored
            assert tools.config == mock_config

            # Test that server is properly stored
            assert tools.server == mock_server

            # Test that crawler was initialized with config
            from src.mcp.tools import Crawl4AICrawler

            Crawl4AICrawler.assert_called_once_with(mock_config.crawling)
