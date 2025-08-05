"""
Unit tests for FastMCP setup functionality.

Tests the FastMCP server creation and tool registration functions.
"""

from unittest.mock import MagicMock, patch

import pytest

from src.mcp.fastmcp_setup import create_fastmcp_server, register_crawl4ai_tools, register_plugins_with_server


class TestCreateFastMCPServer:
    """Test cases for the create_fastmcp_server function."""

    @pytest.fixture
    def mock_fastmcp(self):
        """Create a mock FastMCP setup."""
        mock_fastmcp_class = MagicMock()
        mock_server = MagicMock()
        mock_fastmcp_class.return_value = mock_server

        mock_fastmcp_module = MagicMock()
        mock_fastmcp_module.FastMCP = mock_fastmcp_class

        with patch.dict('sys.modules', {'mcp.server.fastmcp': mock_fastmcp_module}):
            yield mock_fastmcp_class, mock_server

    def test_create_fastmcp_server_default_name(self, mock_fastmcp):
        """Test creating FastMCP server with default name."""
        mock_fastmcp_class, mock_server = mock_fastmcp

        # Test server creation
        result = create_fastmcp_server()

        # Verify FastMCP was called with default name
        mock_fastmcp_class.assert_called_once_with("crawl4ai-mcp")
        assert result == mock_server

    def test_create_fastmcp_server_custom_name(self, mock_fastmcp):
        """Test creating FastMCP server with custom name."""
        mock_fastmcp_class, mock_server = mock_fastmcp

        # Test server creation with custom name
        custom_name = "custom-mcp-server"
        result = create_fastmcp_server(custom_name)

        # Verify FastMCP was called with custom name
        mock_fastmcp_class.assert_called_once_with(custom_name)
        assert result == mock_server

    def test_create_fastmcp_server_with_empty_name(self, mock_fastmcp):
        """Test creating FastMCP server with empty name."""
        mock_fastmcp_class, mock_server = mock_fastmcp

        # Test server creation with empty name
        result = create_fastmcp_server("")

        # Verify FastMCP was called with empty name
        mock_fastmcp_class.assert_called_once_with("")
        assert result == mock_server

    def test_create_fastmcp_server_with_none_name(self, mock_fastmcp):
        """Test creating FastMCP server with None name."""
        mock_fastmcp_class, mock_server = mock_fastmcp

        # Test server creation with None name
        result = create_fastmcp_server(None)

        # Verify FastMCP was called with None name
        mock_fastmcp_class.assert_called_once_with(None)
        assert result == mock_server


class TestRegisterPluginsWithServer:
    """Test cases for the register_plugins_with_server function."""

    def test_register_plugins_with_server_success(self):
        """Test successful plugin registration with behavior verification."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the plugin registry and get_logger
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            # Create mock logger and registry
            mock_logger = MagicMock()
            mock_registry = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_registry_class.return_value = mock_registry
            
            # Mock registry methods
            mock_registry.list_plugins.return_value = ["health", "crawling", "metrics"]

            # Test plugin registration
            result = register_plugins_with_server(mock_server, mock_config)

            # Verify logger calls
            mock_logger.info.assert_any_call("Starting plugin-based tool registration with FastMCP server")
            mock_logger.info.assert_any_call("Plugin-based tool registration completed successfully", plugins_registered=3)

            # Verify plugin registry was created and used
            mock_registry_class.assert_called_once()
            mock_registry.register_all_plugins.assert_called_once_with(mock_config)
            mock_registry.register_tools_with_server.assert_called_once_with(mock_server)

            # Verify the returned registry
            assert result == mock_registry

    def test_register_plugins_with_server_failure(self):
        """Test plugin registration when it fails."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the plugin registry to raise an exception
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            # Create mock logger and registry that fails
            mock_logger = MagicMock()
            mock_registry = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_registry_class.return_value = mock_registry
            
            # Make registry registration fail
            mock_registry.register_all_plugins.side_effect = Exception("Plugin registration failed")

            # Test plugin registration failure
            with pytest.raises(Exception, match="Plugin registration failed"):
                register_plugins_with_server(mock_server, mock_config)

            # Verify error was logged
            mock_logger.error.assert_called_once()


class TestRegisterCrawl4AITools:
    """Test cases for the register_crawl4ai_tools function (deprecated)."""

    def test_register_crawl4ai_tools_success(self):
        """Test successful tool registration with behavior verification."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the plugin registry and get_logger
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            # Create mock logger and registry
            mock_logger = MagicMock()
            mock_registry = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_registry_class.return_value = mock_registry
            
            # Mock registry methods
            mock_registry.list_plugins.return_value = ["health", "crawling"]

            # Test tool registration (legacy function now calls plugin system)
            result = register_crawl4ai_tools(mock_server, mock_config)

            # Verify deprecation warning was logged
            mock_logger.warning.assert_any_call(
                "Using deprecated register_crawl4ai_tools function. "
                "Please update to use register_plugins_with_server."
            )

            # Verify plugin registry was created and used
            mock_registry_class.assert_called_once()
            mock_registry.register_all_plugins.assert_called_once_with(mock_config)
            mock_registry.register_tools_with_server.assert_called_once_with(mock_server)

            # Verify the returned registry
            assert result == mock_registry

    def test_register_crawl4ai_tools_with_different_config(self):
        """Test tool registration with different config."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_config.server.log_level = "DEBUG"

        # Mock the plugin registry
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            # Create mock logger and registry
            mock_logger = MagicMock()
            mock_registry = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_registry_class.return_value = mock_registry

            # Test tool registration
            result = register_crawl4ai_tools(mock_server, mock_config)

            # Verify registry was created and used
            mock_registry.register_all_plugins.assert_called_once_with(mock_config)
            assert result == mock_registry

    def test_register_crawl4ai_tools_with_none_server(self):
        """Test tool registration with None server."""
        # Create mock config
        mock_config = MagicMock()

        # Mock the plugin registry
        with (
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class,
            patch("src.mcp.fastmcp_setup.get_logger")
        ):
            mock_registry = MagicMock()
            mock_registry_class.return_value = mock_registry

            # Test tool registration with None server
            result = register_crawl4ai_tools(None, mock_config)

            # Verify registry was created and used
            mock_registry.register_tools_with_server.assert_called_once_with(None)
            assert result == mock_registry

    def test_register_crawl4ai_tools_with_none_config(self):
        """Test tool registration with None config."""
        # Create mock server
        mock_server = MagicMock()

        # Mock the plugin registry
        with (
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class,
            patch("src.mcp.fastmcp_setup.get_logger")
        ):
            mock_registry = MagicMock()
            mock_registry_class.return_value = mock_registry

            # Test tool registration with None config
            result = register_crawl4ai_tools(mock_server, None)

            # Verify registry was created and used
            mock_registry.register_all_plugins.assert_called_once_with(None)
            assert result == mock_registry

    def test_register_crawl4ai_tools_logging_verification(self):
        """Test that deprecation warning is logged."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the plugin registry and logger
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            mock_logger = MagicMock()
            mock_registry = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_registry_class.return_value = mock_registry

            # Test tool registration
            register_crawl4ai_tools(mock_server, mock_config)

            # Verify deprecation warning was logged
            mock_logger.warning.assert_any_call(
                "Using deprecated register_crawl4ai_tools function. "
                "Please update to use register_plugins_with_server."
            )

    def test_register_crawl4ai_tools_import_error_handling(self):
        """Test tool registration when plugin registry fails."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the plugin registry to fail
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class
        ):
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            
            # Make registry construction fail
            mock_registry_class.side_effect = ImportError("Plugin system not available")

            # Test tool registration with import error
            with pytest.raises(ImportError, match="Plugin system not available"):
                register_crawl4ai_tools(mock_server, mock_config)

            # Verify logger was called
            mock_get_logger.assert_called_with("src.mcp.fastmcp_setup")


class TestFastMCPSetupIntegration:
    """Integration tests for FastMCP setup functionality."""

    @pytest.fixture
    def mock_fastmcp(self):
        """Create a mock FastMCP setup."""
        mock_fastmcp_class = MagicMock()
        mock_server = MagicMock()
        mock_fastmcp_class.return_value = mock_server

        mock_fastmcp_module = MagicMock()
        mock_fastmcp_module.FastMCP = mock_fastmcp_class

        with patch.dict('sys.modules', {'mcp.server.fastmcp': mock_fastmcp_module}):
            yield mock_fastmcp_class, mock_server

    def test_full_setup_workflow(self, mock_fastmcp):
        """Test complete FastMCP setup workflow."""
        mock_fastmcp_class, mock_server = mock_fastmcp

        # Mock other dependencies
        with (
            patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
            patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class,
        ):
            # Create mock instances
            mock_registry = MagicMock()
            mock_logger = MagicMock()

            mock_registry_class.return_value = mock_registry
            mock_get_logger.return_value = mock_logger

            # Create mock config
            mock_config = MagicMock()

            # Test complete workflow
            server = create_fastmcp_server("test-server")
            registry = register_plugins_with_server(server, mock_config)

            # Verify all components were created correctly
            mock_fastmcp_class.assert_called_once_with("test-server")
            mock_registry_class.assert_called_once()
            mock_registry.register_all_plugins.assert_called_once_with(mock_config)
            mock_registry.register_tools_with_server.assert_called_once_with(mock_server)
            assert server == mock_server
            assert registry == mock_registry

    def test_setup_with_different_server_names(self, mock_fastmcp):
        """Test setup with different server names."""
        server_names = ["server1", "server2", "test-mcp", "crawl4ai-mcp"]
        mock_fastmcp_class, mock_server = mock_fastmcp

        for name in server_names:
            # Reset the mock for each iteration
            mock_fastmcp_class.reset_mock()

            # Test server creation
            result = create_fastmcp_server(name)

            # Verify server was created with correct name
            mock_fastmcp_class.assert_called_once_with(name)
            assert result == mock_server

    def test_setup_with_different_config_types(self):
        """Test setup with different config types."""
        # Create different types of mock configs
        configs = [
            MagicMock(),
            MagicMock(server=MagicMock(log_level="DEBUG")),
            MagicMock(server=MagicMock(log_level="INFO")),
            MagicMock(server=MagicMock(log_level="WARNING")),
        ]

        for config in configs:
            # Mock dependencies
            with (
                patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger,
                patch("src.mcp.fastmcp_setup.PluginRegistry") as mock_registry_class,
            ):
                # Create mock instances
                mock_server = MagicMock()
                mock_registry = MagicMock()
                mock_logger = MagicMock()

                mock_registry_class.return_value = mock_registry
                mock_get_logger.return_value = mock_logger

                # Test plugin registration with different configs
                result = register_plugins_with_server(mock_server, config)

                # Verify registry was created with correct config
                mock_registry.register_all_plugins.assert_called_once_with(config)
                assert result == mock_registry
