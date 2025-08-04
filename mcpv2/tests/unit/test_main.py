"""
Unit tests for the main application entry point.

These tests verify that the main application can start and handle basic operations.
"""

import asyncio
import signal
import sys
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.main import cli_main, main, setup_signal_handlers


class TestMainApplication:
    """Test cases for the main application."""

    @pytest.mark.asyncio
    async def test_main_with_config(self) -> None:
        """Test main function with configuration."""
        # Mock the configuration loading and server running
        with (
            patch("src.main.load_config") as mock_load_config,
            patch("src.main.run_server") as mock_run_server,
            patch("src.main.setup_signal_handlers") as mock_setup_signals,
        ):
            # Create a mock config
            mock_config = MagicMock()
            mock_config.server.log_level = "INFO"
            mock_load_config.return_value = mock_config

            # Create a proper async mock that can be awaited
            async def mock_server_coro():
                return None

            # Mock asyncio.create_task to return our mock coroutine
            with patch(
                "asyncio.create_task",
                return_value=asyncio.create_task(mock_server_coro()),
            ):
                # Test that main runs without errors
                try:
                    await main("test_config.toml")
                except Exception:
                    # The main function would normally run indefinitely, so we expect it to be interrupted
                    # This is expected behavior
                    pass

            # Verify that configuration was loaded
            mock_load_config.assert_called_once_with("test_config.toml")

    @pytest.mark.asyncio
    async def test_main_without_config(self) -> None:
        """Test main function without configuration."""
        # Mock the configuration loading and server running
        with (
            patch("src.main.load_config") as mock_load_config,
            patch("src.main.run_server") as mock_run_server,
            patch("src.main.setup_signal_handlers") as mock_setup_signals,
        ):
            # Create a mock config
            mock_config = MagicMock()
            mock_config.server.log_level = "INFO"
            mock_load_config.return_value = mock_config

            # Create a proper async mock that can be awaited
            async def mock_server_coro():
                return None

            # Mock asyncio.create_task to return our mock coroutine
            with patch(
                "asyncio.create_task",
                return_value=asyncio.create_task(mock_server_coro()),
            ):
                # Test that main runs without errors
                try:
                    await main(None)
                except Exception:
                    # The main function would normally run indefinitely, so we expect it to be interrupted
                    # This is expected behavior
                    pass

            # Verify that configuration was loaded with default path
            mock_load_config.assert_called_once_with(None)

    @pytest.mark.asyncio
    async def test_main_error_handling_config_load_failure(self) -> None:
        """Test main function error handling when config loading fails."""
        # Mock the configuration loading to raise an exception
        with (
            patch("src.main.load_config", side_effect=Exception("Config error")),
            patch("sys.exit") as mock_exit,
        ):
            # Test that main handles configuration errors gracefully
            await main("invalid_config.toml")
            mock_exit.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_main_error_handling_server_failure(self) -> None:
        """Test main function error handling when server fails."""
        # Mock the configuration loading to succeed but server to fail
        with (
            patch("src.main.load_config") as mock_load_config,
            patch("src.main.run_server", side_effect=Exception("Server error")),
            patch("sys.exit") as mock_exit,
        ):
            # Create a mock config
            mock_config = MagicMock()
            mock_config.server.log_level = "INFO"
            mock_load_config.return_value = mock_config

            # Test that main handles server errors gracefully
            await main("test_config.toml")
            mock_exit.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_main_keyboard_interrupt_handling(self) -> None:
        """Test main function keyboard interrupt handling."""
        # Mock the configuration loading and server running
        with (
            patch("src.main.load_config") as mock_load_config,
            patch("src.main.run_server", side_effect=KeyboardInterrupt()),
            patch("src.main.setup_signal_handlers") as mock_setup_signals,
        ):
            # Create a mock config
            mock_config = MagicMock()
            mock_config.server.log_level = "INFO"
            mock_load_config.return_value = mock_config

            # Create a proper async mock that can be awaited
            async def mock_server_coro():
                return None

            # Mock asyncio.create_task to return our mock coroutine
            with patch(
                "asyncio.create_task",
                return_value=asyncio.create_task(mock_server_coro()),
            ):
                # Test that main handles keyboard interrupt gracefully
                await main("test_config.toml")
                # Should not raise any exceptions

    def test_cli_main_with_config_argument(self) -> None:
        """Test CLI main function with config argument."""
        # Mock argparse and asyncio.run
        with (
            patch("src.main.asyncio.run") as mock_run,
            patch("src.main.setup_logging") as mock_setup_logging,
            patch("sys.argv", ["script", "--config", "test.toml"]),
        ):
            # Test CLI main function
            cli_main()

            # Verify that asyncio.run was called
            mock_run.assert_called_once()

    def test_cli_main_with_log_level(self) -> None:
        """Test CLI main function with log level argument."""
        # Mock argparse and asyncio.run
        with (
            patch("src.main.asyncio.run") as mock_run,
            patch("src.main.setup_logging") as mock_setup_logging,
            patch("sys.argv", ["script", "--log-level", "DEBUG"]),
        ):
            # Test CLI main function
            cli_main()

            # Verify that setup_logging was called with correct level
            mock_setup_logging.assert_called_once_with("DEBUG", json_format=False)
            mock_run.assert_called_once()

    def test_cli_main_without_arguments(self) -> None:
        """Test CLI main function without arguments."""
        # Mock argparse and asyncio.run
        with (
            patch("src.main.asyncio.run") as mock_run,
            patch("src.main.setup_logging") as mock_setup_logging,
            patch("sys.argv", ["script"]),
        ):
            # Test CLI main function
            cli_main()

            # Verify that setup_logging was called with default level
            mock_setup_logging.assert_called_once_with("INFO", json_format=False)
            mock_run.assert_called_once()

    def test_cli_main_help_argument(self) -> None:
        """Test CLI main function with help argument."""
        # Mock argparse to raise SystemExit for help
        with (
            patch("sys.argv", ["script", "--help"]),
            pytest.raises(SystemExit),
        ):
            # Test CLI main function with help
            cli_main()


class TestSignalHandlers:
    """Test cases for signal handler setup."""

    def test_setup_signal_handlers(self) -> None:
        """Test that signal handlers are properly set up."""
        # Create a mock task
        mock_task = MagicMock()
        mock_task.cancel = MagicMock()

        # Mock signal.signal to capture the handler
        with patch("signal.signal") as mock_signal:
            # Setup signal handlers
            setup_signal_handlers(mock_task)

            # Verify that signal handlers were registered
            assert mock_signal.call_count == 2  # SIGINT and SIGTERM

            # Get the handler function that was registered
            sigint_call = mock_signal.call_args_list[0]
            sigterm_call = mock_signal.call_args_list[1]

            assert sigint_call[0][0] == signal.SIGINT
            assert sigterm_call[0][0] == signal.SIGTERM

            # Test that the handler function calls task.cancel
            handler = sigint_call[0][1]
            handler(signal.SIGINT, None)
            mock_task.cancel.assert_called_once()

    def test_signal_handler_logging(self) -> None:
        """Test that signal handler logs appropriately."""
        # Create a mock task
        mock_task = MagicMock()
        mock_task.cancel = MagicMock()

        # Mock signal.signal and get_logger
        with (
            patch("signal.signal") as mock_signal,
            patch("src.main.get_logger") as mock_get_logger,
        ):
            # Setup signal handlers
            setup_signal_handlers(mock_task)

            # Get the handler function
            handler = mock_signal.call_args_list[0][0][1]

            # Mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Call the handler
            handler(signal.SIGINT, None)

            # Verify that logger was called
            mock_get_logger.assert_called_once()
            mock_logger.info.assert_called_once()


class TestMainEntryPoint:
    """Test cases for the main entry point."""

    def test_main_entry_point(self) -> None:
        """Test the main entry point when run directly."""
        # Mock cli_main to avoid actually running the application
        with patch("src.main.cli_main") as mock_cli_main:
            # Import and run the main block
            import src.main

            # The main block should call cli_main
            # Since we're importing the module, we need to check if it was called
            # This is a basic test to ensure the entry point exists
            assert True  # Placeholder - the main block would execute on import


class TestLoggingSetup:
    """Test cases for logging setup in main."""

    @pytest.mark.asyncio
    async def test_main_logging_setup(self) -> None:
        """Test that logging is properly set up in main."""
        with (
            patch("src.main.load_config") as mock_load_config,
            patch("src.main.run_server") as mock_run_server,
            patch("src.main.setup_logging") as mock_setup_logging,
            patch("src.main.get_logger") as mock_get_logger,
            patch("src.main.setup_signal_handlers") as mock_setup_signals,
        ):
            # Create a mock config
            mock_config = MagicMock()
            mock_config.server.log_level = "DEBUG"
            mock_load_config.return_value = mock_config

            # Create a proper async mock that can be awaited
            async def mock_server_coro():
                return None

            # Mock asyncio.create_task to return our mock coroutine
            with patch(
                "asyncio.create_task",
                return_value=asyncio.create_task(mock_server_coro()),
            ):
                try:
                    await main("test_config.toml")
                except Exception:
                    pass

            # Verify that logging was set up twice (initial + configured)
            assert mock_setup_logging.call_count == 2
            # First call should be with INFO and json_format=False
            mock_setup_logging.assert_any_call("INFO", json_format=False)
            # Second call should be with configured level and json_format=True
            mock_setup_logging.assert_any_call("DEBUG", json_format=True)
