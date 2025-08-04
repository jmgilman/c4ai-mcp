"""
Unit tests for the logging utilities.

These tests verify that the logging configuration works correctly.
"""

import logging
from unittest.mock import MagicMock, patch

import pytest

from src.utils.logging import get_logger, set_log_level, setup_logging


class TestLoggingUtilities:
    """Test cases for logging utilities."""

    def test_setup_logging_default(self) -> None:
        """Test setup_logging with default parameters."""
        # Mock structlog.configure to avoid actual configuration
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
        ):
            setup_logging()

            # Verify that structlog was configured
            mock_configure.assert_called_once()

            # Verify that basic logging was configured
            mock_basic_config.assert_called_once()

    def test_setup_logging_with_level(self) -> None:
        """Test setup_logging with specific log level."""
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
            patch("src.utils.logging.logging.basicConfig") as mock_basic_config,
        ):
            setup_logging("DEBUG", json_format=False)

            # Verify that structlog was configured
            mock_configure.assert_called_once()

            # Verify that basic logging was configured
            mock_basic_config.assert_called_once()

    def test_get_logger(self) -> None:
        """Test get_logger function."""
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            result = get_logger("test_logger")

            # Verify that structlog.get_logger was called
            mock_get_logger.assert_called_once_with("test_logger")
            assert result == mock_logger

    def test_get_logger_no_name(self) -> None:
        """Test get_logger function without name."""
        with patch("src.utils.logging.structlog.get_logger") as mock_get_logger:
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger

            result = get_logger()

            # Verify that structlog.get_logger was called with None
            mock_get_logger.assert_called_once_with(None)
            assert result == mock_logger

    def test_set_log_level(self) -> None:
        """Test set_log_level function."""
        with (
            patch("src.utils.logging.logging.getLogger") as mock_get_logger,
            patch("src.utils.logging.get_logger") as mock_get_logger_util,
        ):
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_get_logger_util.return_value = mock_logger

            set_log_level("DEBUG")

            # Verify that logging.getLogger was called
            mock_get_logger.assert_called_once()

            # Verify that setLevel was called with DEBUG
            mock_logger.setLevel.assert_called_once_with(logging.DEBUG)

    def test_setup_logging_invalid_level(self) -> None:
        """Test setup_logging with invalid log level."""
        with (
            patch("src.utils.logging.structlog.configure") as mock_configure,
        ):
            # Should not raise an exception, should use INFO as default
            setup_logging("INVALID_LEVEL")

            # Verify that structlog was configured
            mock_configure.assert_called_once()

    def test_logging_integration(self) -> None:
        """Test basic logging integration."""
        # This test verifies that the logging functions can be called without errors
        # In a real implementation, we would test actual logging output

        # Test that setup_logging can be called
        try:
            setup_logging("INFO", json_format=False)
        except Exception as e:
            pytest.fail(f"setup_logging failed: {e}")

        # Test that get_logger can be called
        try:
            logger = get_logger("test")
            assert logger is not None
        except Exception as e:
            pytest.fail(f"get_logger failed: {e}")

        # Test that set_log_level can be called
        try:
            set_log_level("INFO")
        except Exception as e:
            pytest.fail(f"set_log_level failed: {e}")
