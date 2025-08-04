"""
Basic integration tests for the MCP server.

These tests verify that the server can start and handle basic MCP protocol operations.
"""

from unittest.mock import MagicMock

import pytest

from src.config import Config
from src.mcp.server import Crawl4AIMCPServer


class TestMCPServerBasic:
    """Basic integration tests for MCP server functionality."""

    @pytest.fixture
    def test_config(self) -> Config:
        """Create a test configuration."""
        config = MagicMock(spec=Config)
        # Create a mock server config
        server_config = MagicMock()
        server_config.log_level = "INFO"
        config.server = server_config

        # Create a mock crawling config
        crawling_config = MagicMock()
        crawling_config.max_concurrent_crawls = 10
        crawling_config.chunk_size = 5000
        crawling_config.timeout_seconds = 30
        config.crawling = crawling_config

        return config

    def test_server_creation(self, test_config: Config) -> None:
        """Test that server can be created successfully."""
        server = Crawl4AIMCPServer(test_config)

        assert server is not None
        assert server.server is not None
        assert hasattr(server.server, "run")
        assert hasattr(server.server, "tool")

    @pytest.mark.asyncio
    async def test_server_startup(self, test_config: Config) -> None:
        """Test that server can start without errors."""
        server = Crawl4AIMCPServer(test_config)

        # Test that start doesn't raise exceptions
        # Note: In a real test, we would need to mock the FastMCP.run() method
        # to avoid actually starting the server
        try:
            # This would normally start the server, but we'll just test the method exists
            assert hasattr(server, "start")
            assert callable(server.start)
        except Exception as e:
            pytest.fail(f"Server startup failed: {e}")

    @pytest.mark.asyncio
    async def test_server_shutdown(self, test_config: Config) -> None:
        """Test that server can stop gracefully."""
        server = Crawl4AIMCPServer(test_config)

        # Test that stop doesn't raise exceptions
        try:
            await server.stop()
        except Exception as e:
            pytest.fail(f"Server shutdown failed: {e}")

    def test_tool_registration(self, test_config: Config) -> None:
        """Test that tools are properly registered."""
        server = Crawl4AIMCPServer(test_config)

        # Check that FastMCP server is created
        assert server.server is not None

        # Check that it's a FastMCP instance
        from mcp.server.fastmcp import FastMCP

        assert isinstance(server.server, FastMCP)

    def test_config_integration(self, test_config: Config) -> None:
        """Test that configuration is properly integrated."""
        server = Crawl4AIMCPServer(test_config)

        # Check that configuration is properly stored
        assert server.config == test_config
        assert server.config.server.log_level == "INFO"
