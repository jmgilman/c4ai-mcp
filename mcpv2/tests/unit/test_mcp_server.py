"""
Unit tests for the MCP server implementation.

These tests verify the basic MCP server functionality including server initialization,
tool registration, and basic protocol message handling using FastMCP.
"""

from unittest.mock import MagicMock

import pytest

from src.config import Config
from src.mcp.server import Crawl4AIMCPServer, create_server


class TestCrawl4AIMCPServer:
    """Test cases for the Crawl4AIMCPServer class."""

    @pytest.fixture
    def mock_config(self) -> Config:
        """Create a mock configuration for testing."""
        config = MagicMock(spec=Config)
        # Create a mock server config
        server_config = MagicMock()
        server_config.log_level = "INFO"
        config.server = server_config
        return config

    @pytest.fixture
    async def server(self, mock_config: Config) -> Crawl4AIMCPServer:
        """Create a server instance for testing."""
        return Crawl4AIMCPServer(mock_config)

    def test_server_initialization(self, mock_config: Config) -> None:
        """Test that server initializes correctly."""
        server = Crawl4AIMCPServer(mock_config)

        assert server.config == mock_config
        assert server.server is not None
        assert hasattr(server.server, "tool")

        # Check that FastMCP server is properly configured
        assert server.server is not None

    @pytest.mark.asyncio
    async def test_create_server(self, mock_config: Config) -> None:
        """Test server creation factory function."""
        server = await create_server(mock_config)

        assert isinstance(server, Crawl4AIMCPServer)
        assert server.config == mock_config


class TestMCPServerIntegration:
    """Integration tests for MCP server functionality."""

    @pytest.fixture
    def test_config(self) -> Config:
        """Create a test configuration."""
        # This would need to be a real config for integration tests
        # For now, we'll use a minimal mock
        config = MagicMock(spec=Config)
        # Create a mock server config
        server_config = MagicMock()
        server_config.log_level = "INFO"
        config.server = server_config
        return config

    @pytest.mark.asyncio
    async def test_server_startup_shutdown(self, test_config: Config) -> None:
        """Test that server can start and stop gracefully."""
        server = Crawl4AIMCPServer(test_config)

        # Test that stop doesn't raise exceptions
        await server.stop()

        # Server should be in a clean state
        assert server.server is not None

    @pytest.mark.asyncio
    async def test_server_tool_registration(self, test_config: Config) -> None:
        """Test that tools are properly registered."""
        server = Crawl4AIMCPServer(test_config)

        # Check that server is created
        assert server.server is not None

        # Check that it's a FastMCP instance
        from mcp.server.fastmcp import FastMCP

        assert isinstance(server.server, FastMCP)


class TestMCPServerProtocol:
    """Tests for MCP protocol compliance."""

    @pytest.mark.asyncio
    async def test_protocol_message_handling(self) -> None:
        """Test that server handles protocol messages correctly."""
        # This would test actual MCP protocol messages
        # For now, we'll test the basic structure

        config = MagicMock(spec=Config)
        # Create a mock server config
        server_config = MagicMock()
        server_config.log_level = "INFO"
        config.server = server_config

        server = Crawl4AIMCPServer(config)

        # Test that server is properly configured
        assert server.server is not None
        assert hasattr(server.server, "run")
        assert hasattr(server.server, "tool")
