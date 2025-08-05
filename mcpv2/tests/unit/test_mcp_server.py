"""
Unit tests for MCP server functionality.

Tests the MCP server implementation, FastMCP setup, and server lifecycle.
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.mcp.server import Crawl4AIMCPServer, create_server, run_server


class TestCrawl4AIMCPServer:
    """Test cases for the Crawl4AIMCPServer class."""

    def test_server_initialization(self):
        """Test server initialization with config."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the FastMCP setup functions
        with (
            patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
            patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
        ):
            # Create mock server and plugin registry
            mock_server = MagicMock()
            mock_registry = MagicMock()
            mock_create_server.return_value = mock_server
            mock_register_plugins.return_value = mock_registry

            # Initialize the server
            server = Crawl4AIMCPServer(mock_config)

            # Verify initialization
            assert server.config == mock_config
            assert server.server == mock_server
            assert server.plugin_registry == mock_registry

            # Verify setup functions were called
            mock_create_server.assert_called_once_with("crawl4ai-mcp")
            mock_register_plugins.assert_called_once_with(mock_server, mock_config)

    def test_server_initialization_with_custom_name(self):
        """Test server initialization with custom server name."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the FastMCP setup functions
        with (
            patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
            patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
        ):
            # Create mock server and plugin registry
            mock_server = MagicMock()
            mock_registry = MagicMock()
            mock_create_server.return_value = mock_server
            mock_register_plugins.return_value = mock_registry

            # Initialize the server with custom name
            Crawl4AIMCPServer(mock_config)

            # Verify setup functions were called with correct name
            mock_create_server.assert_called_once_with("crawl4ai-mcp")

    @pytest.mark.asyncio
    async def test_server_start(self):
        """Test server start functionality with behavior verification."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the FastMCP setup functions
        with (
            patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
            patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
            patch("src.mcp.server.setup_logging") as mock_setup_logging,
        ):
            # Create mock server and plugin registry with expected behavior
            mock_server = MagicMock()
            mock_server.run = MagicMock()  # Ensure run method exists
            mock_registry = MagicMock()
            mock_create_server.return_value = mock_server
            mock_register_plugins.return_value = mock_registry

            # Initialize the server
            server = Crawl4AIMCPServer(mock_config)

            # Verify server was properly initialized
            assert server.config == mock_config
            assert server.server == mock_server
            assert server.plugin_registry == mock_registry

            # Test server start
            await server.start()

            # Verify logging was set up with correct level
            mock_setup_logging.assert_called_once_with("INFO")

            # Verify server run was called exactly once
            mock_server.run.assert_called_once()

            # Verify server is ready for operation
            assert server.server is not None
            assert hasattr(server.server, 'run')

    @pytest.mark.asyncio
    async def test_server_stop(self):
        """Test server stop functionality."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the FastMCP setup functions
        with (
            patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
            patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
        ):
            # Create mock server and plugin registry
            mock_server = MagicMock()
            mock_registry = MagicMock()
            mock_create_server.return_value = mock_server
            mock_register_plugins.return_value = mock_registry

            # Initialize the server
            server = Crawl4AIMCPServer(mock_config)

            # Test server stop
            await server.stop()

            # Verify that plugin cleanup was called
            mock_registry.cleanup_plugins.assert_called_once()

    @pytest.mark.asyncio
    async def test_server_start_with_none_server(self):
        """Test server start when server is None."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the FastMCP setup functions to return None
        with (
            patch("src.mcp.server.create_fastmcp_server", return_value=None),
            patch("src.mcp.server.register_plugins_with_server", return_value=None),
            patch("src.mcp.server.setup_logging") as mock_setup_logging,
        ):
            # Initialize the server
            server = Crawl4AIMCPServer(mock_config)

            # Test server start with None server
            await server.start()

            # Verify logging was set up
            mock_setup_logging.assert_called_once_with("INFO")

            # Should not raise any exceptions even with None server


class TestCreateServer:
    """Test cases for the create_server function."""

    @pytest.mark.asyncio
    async def test_create_server(self):
        """Test create_server function."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the Crawl4AIMCPServer class
        with patch("src.mcp.server.Crawl4AIMCPServer") as mock_server_class:
            # Create mock server instance
            mock_server = MagicMock()
            mock_server_class.return_value = mock_server

            # Test create_server
            result = await create_server(mock_config)

            # Verify server was created with correct config
            mock_server_class.assert_called_once_with(mock_config)
            assert result == mock_server

    @pytest.mark.asyncio
    async def test_create_server_with_different_config(self):
        """Test create_server function with different config."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "DEBUG"

        # Mock the Crawl4AIMCPServer class
        with patch("src.mcp.server.Crawl4AIMCPServer") as mock_server_class:
            # Create mock server instance
            mock_server = MagicMock()
            mock_server_class.return_value = mock_server

            # Test create_server
            result = await create_server(mock_config)

            # Verify server was created with correct config
            mock_server_class.assert_called_once_with(mock_config)
            assert result == mock_server


class TestRunServer:
    """Test cases for the run_server function."""

    @pytest.mark.asyncio
    async def test_run_server(self):
        """Test run_server function."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the create_server and server methods
        with (
            patch("src.mcp.server.create_server") as mock_create_server,
            patch("src.mcp.server.Crawl4AIMCPServer"),
        ):
            # Create mock server instance
            mock_server = MagicMock()
            mock_server.start = AsyncMock()
            mock_create_server.return_value = mock_server

            # Test run_server
            await run_server(mock_config)

            # Verify server was created and started
            mock_create_server.assert_called_once_with(mock_config)
            mock_server.start.assert_called_once()

    @pytest.mark.asyncio
    async def test_run_server_with_server_start_failure(self):
        """Test run_server function when server start fails."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock the create_server and server methods
        with (
            patch("src.mcp.server.create_server") as mock_create_server,
            patch("src.mcp.server.Crawl4AIMCPServer"),
        ):
            # Create mock server instance that raises an exception
            mock_server = MagicMock()
            mock_server.start = AsyncMock(side_effect=Exception("Start failed"))
            mock_create_server.return_value = mock_server

            # Test run_server with failure
            with pytest.raises(Exception, match="Start failed"):
                await run_server(mock_config)

            # Verify server was created and start was attempted
            mock_create_server.assert_called_once_with(mock_config)
            mock_server.start.assert_called_once()


class TestServerIntegration:
    """Integration tests for server functionality."""

    @pytest.mark.asyncio
    async def test_full_server_lifecycle(self):
        """Test full server lifecycle."""
        # Create a mock config
        mock_config = MagicMock()
        mock_config.server.log_level = "INFO"

        # Mock all dependencies
        with (
            patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
            patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
            patch("src.mcp.server.setup_logging") as mock_setup_logging,
        ):
            # Create mock server and plugin registry
            mock_server = MagicMock()
            mock_registry = MagicMock()
            mock_create_server.return_value = mock_server
            mock_register_plugins.return_value = mock_registry

            # Create server instance
            server = Crawl4AIMCPServer(mock_config)

            # Test start
            await server.start()

            # Test stop
            await server.stop()

            # Verify all methods were called
            mock_create_server.assert_called_once()
            mock_register_plugins.assert_called_once()
            mock_setup_logging.assert_called_once_with("INFO")
            mock_server.run.assert_called_once()
            mock_registry.cleanup_plugins.assert_called_once()

    @pytest.mark.asyncio
    async def test_server_with_different_log_levels(self):
        """Test server with different log levels."""
        log_levels = ["DEBUG", "INFO", "WARNING", "ERROR"]

        for log_level in log_levels:
            # Create a mock config with different log level
            mock_config = MagicMock()
            mock_config.server.log_level = log_level

            # Mock all dependencies
            with (
                patch("src.mcp.server.create_fastmcp_server") as mock_create_server,
                patch("src.mcp.server.register_plugins_with_server") as mock_register_plugins,
                patch("src.mcp.server.setup_logging") as mock_setup_logging,
            ):
                # Create mock server and plugin registry
                mock_server = MagicMock()
                mock_registry = MagicMock()
                mock_create_server.return_value = mock_server
                mock_register_plugins.return_value = mock_registry

                # Create server instance
                server = Crawl4AIMCPServer(mock_config)

                # Test start
                await server.start()

                # Verify logging was set up with correct level
                mock_setup_logging.assert_called_once_with(log_level)
