"""
Unit tests for FastMCP setup functionality.

Tests the FastMCP server creation and tool registration functions.
"""

import sys
from unittest.mock import MagicMock, patch

import pytest

from src.mcp.fastmcp_setup import create_fastmcp_server, register_crawl4ai_tools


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


class TestRegisterCrawl4AITools:
    """Test cases for the register_crawl4ai_tools function."""

    def test_register_crawl4ai_tools_success(self):
        """Test successful tool registration with behavior verification."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import inside the function
            with patch("src.mcp.tools.Crawl4AITools") as mock_tools_class:
                # Create mock tools instance with expected attributes
                mock_tools = MagicMock()
                mock_tools.server = mock_server
                mock_tools.config = mock_config
                mock_tools_class.return_value = mock_tools

                # Test tool registration
                result = register_crawl4ai_tools(mock_server, mock_config)

                # Verify logger was called with correct module name
                mock_get_logger.assert_called_once_with("src.mcp.fastmcp_setup")
                
                # Verify specific log messages were called
                mock_logger.info.assert_any_call("Registering Crawl4AI tools with FastMCP server")
                mock_logger.info.assert_any_call("Crawl4AI tools registered successfully")

                # Verify tools were created with correct parameters
                mock_tools_class.assert_called_once_with(mock_server, mock_config)
                
                # Verify the returned tools have expected attributes
                assert result == mock_tools
                assert result.server == mock_server
                assert result.config == mock_config

    def test_register_crawl4ai_tools_with_different_config(self):
        """Test tool registration with different config."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()
        mock_config.server.log_level = "DEBUG"

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import inside the function
            with patch("src.mcp.tools.Crawl4AITools") as mock_tools_class:
                # Create mock tools instance
                mock_tools = MagicMock()
                mock_tools_class.return_value = mock_tools

                # Test tool registration
                result = register_crawl4ai_tools(mock_server, mock_config)

                # Verify tools were created with correct parameters
                mock_tools_class.assert_called_once_with(mock_server, mock_config)
                assert result == mock_tools

    def test_register_crawl4ai_tools_with_none_server(self):
        """Test tool registration with None server."""
        # Create mock config
        mock_config = MagicMock()

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import inside the function
            with patch("src.mcp.tools.Crawl4AITools") as mock_tools_class:
                # Create mock tools instance
                mock_tools = MagicMock()
                mock_tools_class.return_value = mock_tools

                # Test tool registration with None server
                result = register_crawl4ai_tools(None, mock_config)

                # Verify tools were created with None server
                mock_tools_class.assert_called_once_with(None, mock_config)
                assert result == mock_tools

    def test_register_crawl4ai_tools_with_none_config(self):
        """Test tool registration with None config."""
        # Create mock server
        mock_server = MagicMock()

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import inside the function
            with patch("src.mcp.tools.Crawl4AITools") as mock_tools_class:
                # Create mock tools instance
                mock_tools = MagicMock()
                mock_tools_class.return_value = mock_tools

                # Test tool registration with None config
                result = register_crawl4ai_tools(mock_server, None)

                # Verify tools were created with None config
                mock_tools_class.assert_called_once_with(mock_server, None)
                assert result == mock_tools

    def test_register_crawl4ai_tools_logging_verification(self):
        """Test that logging messages are correct."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import inside the function
            with patch("src.mcp.tools.Crawl4AITools") as mock_tools_class:
                # Create mock tools instance
                mock_tools = MagicMock()
                mock_tools_class.return_value = mock_tools

                # Test tool registration
                register_crawl4ai_tools(mock_server, mock_config)

                # Verify specific logging messages
                mock_logger.info.assert_any_call(
                    "Registering Crawl4AI tools with FastMCP server"
                )
                mock_logger.info.assert_any_call(
                    "Crawl4AI tools registered successfully"
                )

    def test_register_crawl4ai_tools_import_error_handling(self):
        """Test tool registration when import fails."""
        # Create mock server and config
        mock_server = MagicMock()
        mock_config = MagicMock()

        # Mock the get_logger function
        with patch("src.mcp.fastmcp_setup.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Mock the Crawl4AITools import to raise an exception
            with patch(
                "src.mcp.tools.Crawl4AITools",
                side_effect=ImportError("Module not found"),
            ):
                # Test tool registration with import error
                with pytest.raises(ImportError, match="Module not found"):
                    register_crawl4ai_tools(mock_server, mock_config)

                # Verify logger was still called
                mock_get_logger.assert_called_once_with("src.mcp.fastmcp_setup")
                mock_logger.info.assert_called_once_with(
                    "Registering Crawl4AI tools with FastMCP server"
                )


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
            patch("src.mcp.tools.Crawl4AITools") as mock_tools_class,
        ):
            # Create mock instances
            mock_tools = MagicMock()
            mock_logger = MagicMock()

            mock_tools_class.return_value = mock_tools
            mock_get_logger.return_value = mock_logger

            # Create mock config
            mock_config = MagicMock()

            # Test complete workflow
            server = create_fastmcp_server("test-server")
            tools = register_crawl4ai_tools(server, mock_config)

            # Verify all components were created correctly
            mock_fastmcp_class.assert_called_once_with("test-server")
            mock_tools_class.assert_called_once_with(mock_server, mock_config)
            assert server == mock_server
            assert tools == mock_tools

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
                patch("src.mcp.tools.Crawl4AITools") as mock_tools_class,
            ):
                # Create mock instances
                mock_server = MagicMock()
                mock_tools = MagicMock()
                mock_logger = MagicMock()

                mock_tools_class.return_value = mock_tools
                mock_get_logger.return_value = mock_logger

                # Test tool registration with different configs
                result = register_crawl4ai_tools(mock_server, config)

                # Verify tools were created with correct config
                mock_tools_class.assert_called_once_with(mock_server, config)
                assert result == mock_tools
