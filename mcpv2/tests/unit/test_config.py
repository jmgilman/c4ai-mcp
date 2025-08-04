"""
Unit tests for configuration functionality.

Tests the configuration loading, validation, and management functions.
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest
import toml

from src.config import (
    Config,
    load_config,
    OpenRouterConfig,
    SupabaseConfig,
    ServerConfig,
)


class TestConfig:
    """Test cases for the Config class."""

    def test_config_initialization_defaults(self):
        """Test Config initialization with default values."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            # Create config with required fields
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
            )

            # Verify default values
            assert config.server.log_level == "INFO"
            assert config.server.host == "0.0.0.0"
            assert config.server.port == 8051
            assert config.openrouter.api_key == "test_api_key"
            assert config.supabase.url == "https://test.supabase.co"
            assert config.supabase.key == "test_supabase_key"

    def test_config_initialization_with_values(self):
        """Test Config initialization with custom values."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
                server=ServerConfig(log_level="DEBUG", host="127.0.0.1", port=9000),
            )

            # Verify custom values
            assert config.server.log_level == "DEBUG"
            assert config.server.host == "127.0.0.1"
            assert config.server.port == 9000

    def test_config_server_attributes(self):
        """Test Config server attributes."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
            )

            # Verify server attributes exist
            assert hasattr(config.server, "log_level")
            assert hasattr(config.server, "host")
            assert hasattr(config.server, "port")

    def test_config_validation(self):
        """Test Config validation."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
            )

            # Test that config is valid
            assert config is not None
            assert isinstance(config.server.log_level, str)
            assert isinstance(config.server.host, str)
            assert isinstance(config.server.port, int)
            assert isinstance(config.openrouter.api_key, str)
            assert isinstance(config.supabase.url, str)
            assert isinstance(config.supabase.key, str)

    def test_config_repr(self):
        """Test Config string representation."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
            )
            repr_str = repr(config)

            # Verify repr contains config information
            assert "Config" in repr_str
            assert "server" in repr_str

    def test_config_str(self):
        """Test Config string conversion."""
        # Mock environment variables for required fields
        with patch.dict(
            os.environ,
            {
                "OPENROUTER_API_KEY": "test_api_key",
                "SUPABASE_URL": "https://test.supabase.co",
                "SUPABASE_KEY": "test_supabase_key",
            },
        ):
            config = Config(
                openrouter=OpenRouterConfig(api_key="test_api_key"),
                supabase=SupabaseConfig(
                    url="https://test.supabase.co", key="test_supabase_key"
                ),
            )
            str_config = str(config)

            # Verify str contains config information
            assert "Config" in str_config
            assert "server" in str_config


class TestLoadConfig:
    """Test cases for the load_config function."""

    def test_load_config_default_path(self):
        """Test load_config with default path."""
        # Mock toml.load and Path
        mock_config_data = {
            "server": {"log_level": "DEBUG", "host": "127.0.0.1", "port": 9000},
            "openrouter": {
                "api_key": "test_api_key",
                "embedding_model": "text-embedding-3-small",
                "completion_model": "anthropic/claude-3.5-sonnet",
            },
            "supabase": {"url": "https://test.supabase.co", "key": "test_supabase_key"},
        }

        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch("src.config.toml.load", return_value=mock_config_data),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Mock Config.from_environment to return a valid config
            mock_config = MagicMock()
            mock_config.openrouter.api_key = "test_api_key"
            mock_config.supabase.url = "https://test.supabase.co"
            mock_config.supabase.key = "test_supabase_key"
            mock_config.server.log_level = "DEBUG"
            mock_config.server.host = "127.0.0.1"
            mock_config.server.port = 9000
            mock_config.validate_configuration.return_value = None

            with patch("src.config.Config.from_environment", return_value=mock_config):
                # Test load_config with default path
                config = load_config()

                # Verify config was loaded
                assert config is not None
                assert config.server.log_level == "DEBUG"
                assert config.server.host == "127.0.0.1"
                assert config.server.port == 9000
                assert config.openrouter.api_key == "test_api_key"
                assert config.supabase.url == "https://test.supabase.co"

    def test_load_config_custom_path(self):
        """Test load_config with custom path."""
        # Mock toml.load and Path
        mock_config_data = {
            "server": {"log_level": "WARNING", "host": "0.0.0.0", "port": 7000},
            "openrouter": {
                "api_key": "custom_api_key",
                "embedding_model": "text-embedding-3-large",
                "completion_model": "anthropic/claude-3-haiku",
            },
            "supabase": {
                "url": "https://custom.supabase.co",
                "key": "custom_supabase_key",
            },
        }

        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch("src.config.toml.load", return_value=mock_config_data),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with custom path
            config = load_config("custom_config.toml")

            # Verify config was loaded
            assert config is not None
            assert config.server.log_level == "WARNING"
            assert config.server.host == "0.0.0.0"
            assert config.server.port == 7000
            assert config.openrouter.api_key == "custom_api_key"
            assert config.supabase.url == "https://custom.supabase.co"

    def test_load_config_file_not_found(self):
        """Test load_config when file doesn't exist."""
        # Mock Path.exists to return False
        with patch("src.config.Path") as mock_path:
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = False
            mock_path.return_value = mock_path_instance

            # Test load_config with non-existent file
            with pytest.raises(FileNotFoundError, match="Configuration file not found"):
                load_config("nonexistent.toml")

    def test_load_config_toml_error(self):
        """Test load_config when TOML parsing fails."""
        # Mock toml.load to raise an exception
        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch(
                "src.config.toml.load",
                side_effect=toml.TomlDecodeError("Invalid TOML", "", 1),
            ),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with invalid TOML
            with pytest.raises(ValueError, match="Invalid TOML format"):
                load_config("invalid.toml")

    def test_load_config_file_read_error(self):
        """Test load_config when file read fails."""
        # Mock open to raise an exception
        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", side_effect=FileNotFoundError("File not found")),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with file read error
            with pytest.raises(FileNotFoundError, match="File not found"):
                load_config("error.toml")

    def test_load_config_partial_config(self):
        """Test load_config with partial configuration."""
        # Mock toml.load with partial config
        mock_config_data = {
            "server": {
                "log_level": "ERROR"
                # Missing other fields
            },
            "openrouter": {"api_key": "test_api_key"},
            "supabase": {"url": "https://test.supabase.co", "key": "test_supabase_key"},
        }

        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch("src.config.toml.load", return_value=mock_config_data),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with partial config
            config = load_config("partial.toml")

            # Should use defaults for missing fields
            assert config is not None
            assert config.server.log_level == "ERROR"
            assert config.server.host == "0.0.0.0"  # Default
            assert config.server.port == 8051  # Default

    def test_load_config_empty_file(self):
        """Test load_config with empty file."""
        # Mock toml.load with empty config
        mock_config_data = {}

        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch("src.config.toml.load", return_value=mock_config_data),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with empty file
            with pytest.raises(ValueError, match="Invalid configuration"):
                load_config("empty.toml")

    def test_load_config_none_path(self):
        """Test load_config with None path."""
        # Mock the from_environment method to return a valid config
        mock_config = MagicMock()
        mock_config.openrouter.api_key = "test_api_key"
        mock_config.supabase.url = "https://test.supabase.co"
        mock_config.supabase.key = "test_supabase_key"
        mock_config.server.log_level = "INFO"
        mock_config.server.host = "0.0.0.0"
        mock_config.server.port = 8051

        with patch("src.config.Config.from_environment", return_value=mock_config):
            # Test load_config with None path
            config = load_config(None)

            # Should use environment variables
            assert config is not None
            assert config.openrouter.api_key == "test_api_key"
            assert config.supabase.url == "https://test.supabase.co"
            assert config.supabase.key == "test_supabase_key"

    def test_load_config_empty_string_path(self):
        """Test load_config with empty string path."""
        # Mock the from_environment method to return a valid config
        mock_config = MagicMock()
        mock_config.openrouter.api_key = "test_api_key"
        mock_config.supabase.url = "https://test.supabase.co"
        mock_config.supabase.key = "test_supabase_key"
        mock_config.server.log_level = "INFO"
        mock_config.server.host = "0.0.0.0"
        mock_config.server.port = 8051

        with patch("src.config.Config.from_environment", return_value=mock_config):
            # Test load_config with empty string path
            config = load_config("")

            # Should use environment variables
            assert config is not None
            assert config.openrouter.api_key == "test_api_key"
            assert config.supabase.url == "https://test.supabase.co"
            assert config.supabase.key == "test_supabase_key"


class TestConfigIntegration:
    """Integration tests for configuration functionality."""

    def test_config_load_and_validate_integration(self):
        """Test integration between config loading and validation."""
        # Create a temporary config file
        config_data = {
            "server": {"log_level": "DEBUG", "host": "127.0.0.1", "port": 9000},
            "openrouter": {
                "api_key": "test_api_key",
                "embedding_model": "text-embedding-3-small",
                "completion_model": "anthropic/claude-3.5-sonnet",
            },
            "supabase": {"url": "https://test.supabase.co", "key": "test_supabase_key"},
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
            toml.dump(config_data, f)
            config_path = f.name

        try:
            # Test loading config from file
            config = load_config(config_path)

            # Verify config was loaded correctly
            assert config is not None
            assert config.server.log_level == "DEBUG"
            assert config.server.host == "127.0.0.1"
            assert config.server.port == 9000
            assert config.openrouter.api_key == "test_api_key"
            assert config.supabase.url == "https://test.supabase.co"

            # Verify config validation
            assert isinstance(config.server.log_level, str)
            assert isinstance(config.server.host, str)
            assert isinstance(config.server.port, int)
            assert isinstance(config.openrouter.api_key, str)
            assert isinstance(config.supabase.url, str)

        finally:
            # Clean up temporary file
            os.unlink(config_path)

    def test_config_with_different_log_levels(self):
        """Test config with different log levels."""
        log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

        for level in log_levels:
            # Mock toml.load with different log level
            mock_config_data = {
                "server": {"log_level": level, "host": "localhost", "port": 8000},
                "openrouter": {"api_key": "test_api_key"},
                "supabase": {
                    "url": "https://test.supabase.co",
                    "key": "test_supabase_key",
                },
            }

            with (
                patch("src.config.Path") as mock_path,
                patch("builtins.open", mock_open()),
                patch("src.config.toml.load", return_value=mock_config_data),
            ):
                # Mock Path.exists to return True
                mock_path_instance = MagicMock()
                mock_path_instance.exists.return_value = True
                mock_path.return_value = mock_path_instance

                # Test load_config with different log level
                config = load_config("test.toml")

                # Verify log level was set correctly
                assert config.server.log_level == level

    def test_config_with_different_ports(self):
        """Test config with different ports."""
        ports = [8000, 9000, 7000, 10000, 5000]

        for port in ports:
            # Mock toml.load with different port
            mock_config_data = {
                "server": {"log_level": "INFO", "host": "localhost", "port": port},
                "openrouter": {"api_key": "test_api_key"},
                "supabase": {
                    "url": "https://test.supabase.co",
                    "key": "test_supabase_key",
                },
            }

            with (
                patch("src.config.Path") as mock_path,
                patch("builtins.open", mock_open()),
                patch("src.config.toml.load", return_value=mock_config_data),
            ):
                # Mock Path.exists to return True
                mock_path_instance = MagicMock()
                mock_path_instance.exists.return_value = True
                mock_path.return_value = mock_path_instance

                # Test load_config with different port
                config = load_config("test.toml")

                # Verify port was set correctly
                assert config.server.port == port

    def test_config_error_handling_integration(self):
        """Test error handling integration in config loading."""
        # Test with invalid TOML
        with (
            patch("src.config.Path") as mock_path,
            patch("builtins.open", mock_open()),
            patch(
                "src.config.toml.load",
                side_effect=toml.TomlDecodeError("Invalid TOML", "", 1),
            ),
        ):
            # Mock Path.exists to return True
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = True
            mock_path.return_value = mock_path_instance

            # Test load_config with invalid TOML
            with pytest.raises(ValueError, match="Invalid TOML format"):
                load_config("invalid.toml")

        # Test with file not found
        with patch("src.config.Path") as mock_path:
            mock_path_instance = MagicMock()
            mock_path_instance.exists.return_value = False
            mock_path.return_value = mock_path_instance

            # Test load_config with non-existent file
            with pytest.raises(FileNotFoundError, match="Configuration file not found"):
                load_config("nonexistent.toml")
