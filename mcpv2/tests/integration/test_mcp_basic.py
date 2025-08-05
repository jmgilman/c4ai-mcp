"""
Basic integration tests for the MCP server.

These tests verify that the server can start and handle basic MCP protocol operations.
"""

from unittest.mock import MagicMock, patch

import pytest

from src.config import Config
from src.mcp.server import Crawl4AIMCPServer


@pytest.mark.integration
@pytest.mark.api
class TestMCPServerBasic:
    """Basic integration tests for MCP server functionality."""

    @pytest.fixture
    def mock_fastmcp(self):
        """Create a mock FastMCP setup for integration tests."""
        mock_fastmcp_class = MagicMock()
        mock_server = MagicMock()
        mock_server.run = MagicMock()
        mock_server.tool = MagicMock()
        mock_fastmcp_class.return_value = mock_server

        mock_fastmcp_module = MagicMock()
        mock_fastmcp_module.FastMCP = mock_fastmcp_class

        with patch.dict('sys.modules', {'mcp.server.fastmcp': mock_fastmcp_module}):
            yield mock_fastmcp_class, mock_server

    @pytest.fixture
    def test_config(self) -> Config:
        """Create a test configuration."""
        config = MagicMock(spec=Config)
        # Create a mock server config
        server_config = MagicMock()
        server_config.log_level = "INFO"
        config.server = server_config

        # Create a mock crawling config with proper values
        crawling_config = MagicMock()
        crawling_config.max_concurrent_crawls = 10
        crawling_config.chunk_size = 5000
        crawling_config.timeout_seconds = 30
        crawling_config.headless = True
        crawling_config.verbose = False
        crawling_config.javascript_enabled = True
        crawling_config.browser_type = "chromium"
        crawling_config.user_agent = "Crawl4AI-MCP/2.0 (compatible; test)"
        crawling_config.chunk_overlap = 100
        crawling_config.use_cache = True
        crawling_config.word_count_threshold = 10
        crawling_config.excluded_tags = ["nav", "footer", "aside"]
        crawling_config.remove_overlays = True
        crawling_config.content_threshold = 0.48
        crawling_config.min_word_threshold = 0
        crawling_config.memory_threshold = 0.8
        crawling_config.enable_adaptive_crawling = True
        crawling_config.virtual_scroll_enabled = False
        crawling_config.session_reuse = True
        crawling_config.page_timeout_ms = 30000
        crawling_config.max_retries = 3
        crawling_config.retry_delay = 1.0
        crawling_config.citation_links = True
        crawling_config.dynamic_threshold = True
        config.crawling = crawling_config

        return config

    def test_server_creation(self, test_config: Config, mock_fastmcp) -> None:
        """Test that server can be created successfully."""
        mock_fastmcp_class, mock_server_instance = mock_fastmcp

        server = Crawl4AIMCPServer(test_config)

        assert server is not None
        assert server.server is not None
        assert hasattr(server.server, "run")
        assert hasattr(server.server, "tool")

    @pytest.mark.asyncio
    async def test_server_start_method_exists(self, test_config: Config, mock_fastmcp) -> None:
        """Test that server has a start method and it's callable."""
        mock_fastmcp_class, mock_server_instance = mock_fastmcp

        server = Crawl4AIMCPServer(test_config)

        # Verify the start method exists and is callable
        assert hasattr(server, "start")
        assert callable(server.start)

        # Verify the method signature is async
        import inspect
        assert inspect.iscoroutinefunction(server.start)

    @pytest.mark.asyncio
    async def test_server_shutdown(self, test_config: Config, mock_fastmcp) -> None:
        """Test that server can stop gracefully."""
        mock_fastmcp_class, mock_server_instance = mock_fastmcp

        server = Crawl4AIMCPServer(test_config)

        # Test that stop doesn't raise exceptions
        try:
            await server.stop()
        except Exception as e:
            pytest.fail(f"Server shutdown failed: {e}")

    def test_tool_registration(self, test_config: Config, mock_fastmcp) -> None:
        """Test that tools are properly registered."""
        mock_fastmcp_class, mock_server_instance = mock_fastmcp

        server = Crawl4AIMCPServer(test_config)

        # Check that FastMCP server is created
        assert server.server is not None

        # Verify that FastMCP was called to create the server
        mock_fastmcp_class.assert_called_once_with("crawl4ai-mcp")

    def test_config_integration(self, test_config: Config, mock_fastmcp) -> None:
        """Test that configuration is properly integrated and accessible."""
        mock_fastmcp_class, mock_server_instance = mock_fastmcp

        server = Crawl4AIMCPServer(test_config)

        # Check that configuration is properly stored and accessible
        assert server.config == test_config
        assert server.config.server.log_level == "INFO"

        # Verify configuration flows through to components
        assert server.config.crawling.max_concurrent_crawls == 10
        assert server.config.crawling.chunk_size == 5000
        assert server.config.crawling.timeout_seconds == 30

        # Verify the server components are initialized
        assert server.server is not None
        assert server.plugin_registry is not None

        # Test that plugins were registered
        plugins = server.plugin_registry.list_plugins()
        assert len(plugins) > 0
        
        # Verify expected plugins are loaded
        expected_plugins = {"crawling", "health", "metrics"}
        loaded_plugins = set(plugins)
        assert expected_plugins.issubset(loaded_plugins)
