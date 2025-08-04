"""
Unit tests for logging functionality.

Tests the logging setup and configuration functions.
"""

import logging
from unittest.mock import MagicMock, patch

import pytest

from src.utils.logging import get_logger, setup_logging


class TestSetupLogging:
    """Test cases for the setup_logging function."""

    def test_setup_logging_default_values(self):
        """Test setup_logging with default values."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with defaults
            setup_logging()

            # Verify structlog.configure was called
            mock_configure.assert_called_once()

            # Verify basicConfig was called
            mock_basic_config.assert_called_once()
            call_args = mock_basic_config.call_args
            assert call_args[1]["level"] == logging.INFO
            assert call_args[1]["format"] == "%(message)s"
            assert call_args[1]["stream"] is not None

            # Verify logger was created and info was called
            mock_get_logger.assert_called_once()
            mock_logger.info.assert_called_once()

    def test_setup_logging_with_custom_level(self):
        """Test setup_logging with custom log level."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with custom level
            setup_logging("DEBUG")

            # Verify structlog.configure was called
            mock_configure.assert_called_once()

            # Verify basicConfig was called with DEBUG level
            mock_basic_config.assert_called_once()
            call_args = mock_basic_config.call_args
            assert call_args[1]["level"] == logging.DEBUG

    def test_setup_logging_with_json_format(self):
        """Test setup_logging with JSON format."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with JSON format
            setup_logging("INFO", json_format=True)

            # Verify structlog.configure was called
            mock_configure.assert_called_once()

            # Verify basicConfig was called
            mock_basic_config.assert_called_once()
            call_args = mock_basic_config.call_args
            assert call_args[1]["level"] == logging.INFO

    def test_setup_logging_with_different_levels(self):
        """Test setup_logging with different log levels."""
        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

        for level in levels:
            # Mock structlog.configure and logging.basicConfig
            with (
                patch("src.utils.logging.structlog.configure") as mock_configure,
                patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
                patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
            ):
                # Create mock logger
                mock_logger = MagicMock()
                mock_get_logger.return_value = mock_logger

                # Test setup_logging with different level
                setup_logging(level)

                # Verify structlog.configure was called
                mock_configure.assert_called_once()

                # Verify basicConfig was called with correct level
                mock_basic_config.assert_called_once()
                call_args = mock_basic_config.call_args
                expected_level = getattr(logging, level)
                assert call_args[1]["level"] == expected_level

    def test_setup_logging_with_invalid_level(self):
        """Test setup_logging with invalid log level."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with invalid level
            setup_logging("INVALID_LEVEL")

            # Should still call structlog.configure and basicConfig with INFO as fallback
            mock_configure.assert_called_once()
            mock_basic_config.assert_called_once()
            call_args = mock_basic_config.call_args
            assert call_args[1]["level"] == logging.INFO

    def test_setup_logging_with_none_level(self):
        """Test setup_logging with None log level."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with None level - should raise AttributeError
            with pytest.raises(
                AttributeError, match="'NoneType' object has no attribute 'upper'"
            ):
                setup_logging(None)

    def test_setup_logging_with_empty_level(self):
        """Test setup_logging with empty log level."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with empty level
            setup_logging("")

            # Should use INFO as default
            mock_configure.assert_called_once()
            mock_basic_config.assert_called_once()
            call_args = mock_basic_config.call_args
            assert call_args[1]["level"] == logging.INFO

    def test_setup_logging_json_format_configuration(self):
        """Test setup_logging JSON format configuration."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with JSON format
            setup_logging("INFO", json_format=True)

            # Verify structlog.configure was called
            mock_configure.assert_called_once()
            call_args = mock_configure.call_args
            processors = call_args[1]["processors"]

            # Check that JSONRenderer is in the processors
            json_renderer_found = any(
                "JSONRenderer" in str(processor) for processor in processors
            )
            assert json_renderer_found

    def test_setup_logging_standard_format_configuration(self):
        """Test setup_logging standard format configuration."""
        # Mock structlog.configure and logging.basicConfig
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging with standard format
            setup_logging("INFO", json_format=False)

            # Verify structlog.configure was called
            mock_configure.assert_called_once()
            call_args = mock_configure.call_args
            processors = call_args[1]["processors"]

            # Check that ConsoleRenderer is in the processors
            console_renderer_found = any(
                "ConsoleRenderer" in str(processor) for processor in processors
            )
            assert console_renderer_found


class TestGetLogger:
    """Test cases for the get_logger function."""

    def test_get_logger_with_string_name(self):
        """Test get_logger with string name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger with string name
            result = get_logger("test_module")

            # Verify get_logger was called with correct name
            mock_get_logger.assert_called_once_with("test_module")
            assert result == mock_logger

    def test_get_logger_with_module_name(self):
        """Test get_logger with module name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger with module name
            result = get_logger("src.utils.logging")

            # Verify get_logger was called with correct name
            mock_get_logger.assert_called_once_with("src.utils.logging")
            assert result == mock_logger

    def test_get_logger_with_empty_name(self):
        """Test get_logger with empty name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger with empty name
            result = get_logger("")

            # Verify get_logger was called with empty name
            mock_get_logger.assert_called_once_with("")
            assert result == mock_logger

    def test_get_logger_with_none_name(self):
        """Test get_logger with None name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger with None name
            result = get_logger(None)

            # Verify get_logger was called with None name
            mock_get_logger.assert_called_once_with(None)
            assert result == mock_logger

    def test_get_logger_with_special_characters(self):
        """Test get_logger with special characters in name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger with special characters
            result = get_logger("test.module.with.dots")

            # Verify get_logger was called with correct name
            mock_get_logger.assert_called_once_with("test.module.with.dots")
            assert result == mock_logger

    def test_get_logger_multiple_calls_same_name(self):
        """Test get_logger returns same logger for same name."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test get_logger called multiple times with same name
            result1 = get_logger("test_module")
            result2 = get_logger("test_module")

            # Verify get_logger was called twice with same name
            assert mock_get_logger.call_count == 2
            mock_get_logger.assert_any_call("test_module")
            assert result1 == mock_logger
            assert result2 == mock_logger

    def test_get_logger_different_names(self):
        """Test get_logger with different names."""
        # Mock structlog.get_logger
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            # Create mock loggers
            mock_logger1 = MagicMock()
            mock_logger2 = MagicMock()
            mock_get_logger.side_effect = [mock_logger1, mock_logger2]

            # Test get_logger with different names
            result1 = get_logger("module1")
            result2 = get_logger("module2")

            # Verify get_logger was called with different names
            assert mock_get_logger.call_count == 2
            mock_get_logger.assert_any_call("module1")
            mock_get_logger.assert_any_call("module2")
            assert result1 == mock_logger1
            assert result2 == mock_logger2


class TestLoggingIntegration:
    """Integration tests for logging functionality."""

    def test_logging_setup_and_get_logger_integration(self):
        """Test integration between setup_logging and get_logger."""
        # Mock logging functions
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
            patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
        ):
            # Create mock logger
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            # Test setup_logging
            setup_logging("DEBUG", json_format=True)

            # Test get_logger
            result = get_logger("test_module")

            # Verify both functions work together
            mock_configure.assert_called_once()
            mock_get_logger.assert_called_with("test_module")
            assert result == mock_logger

    def test_logging_with_different_formats(self):
        """Test logging with different format configurations."""
        formats = [
            ("INFO", False),
            ("DEBUG", True),
            ("WARNING", False),
            ("ERROR", True),
        ]

        for level, json_format in formats:
            # Mock logging functions
            with (
                patch("src.utils.logging.structlog.configure") as mock_configure,
                patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
                patch("src.utils.logging.structlog.get_logger") as mock_get_logger,
            ):
                # Create mock logger
                mock_logger = MagicMock()
                mock_get_logger.return_value = mock_logger

                # Test setup_logging with different formats
                setup_logging(level, json_format=json_format)

                # Verify structlog.configure was called
                mock_configure.assert_called_once()

                # Verify basicConfig was called
                mock_basic_config.assert_called_once()
                call_args = mock_basic_config.call_args
                expected_level = getattr(logging, level)
                assert call_args[1]["level"] == expected_level

    def test_logging_error_handling(self):
        """Test logging error handling scenarios."""
        # Mock structlog.get_logger to raise an exception
        with patch(
            "src.utils.logging.structlog.get_logger",
            side_effect=Exception("Logger error"),
        ):
            # Test get_logger with error
            with pytest.raises(Exception, match="Logger error"):
                get_logger("test_module")

        # Mock structlog.configure to raise an exception
        with patch(
            "src.utils.logging.structlog.configure",
            side_effect=Exception("Config error"),
        ):
            # Test setup_logging with error
            with pytest.raises(Exception, match="Config error"):
                setup_logging("INFO")
