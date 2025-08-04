"""
Shared test utilities and fixtures for the Crawl4AI MCP Server tests.

This module provides common fixtures and utilities used across all test modules.
"""

import tempfile
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
import toml


@pytest.fixture
def temp_config_file():
    """Create a temporary config file for testing."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
        yield Path(f.name)
    Path(f.name).unlink(missing_ok=True)


@pytest.fixture
def sample_config_data() -> dict[str, Any]:
    """Provide sample configuration data for testing."""
    return {
        "openrouter": {
            "api_key": "test_key_123",
            "embedding_model": "text-embedding-3-small",
            "completion_model": "anthropic/claude-3.5-sonnet",
        },
        "supabase": {"url": "https://test.supabase.co", "key": "test_key_456"},
        "server": {"port": 8051, "host": "0.0.0.0", "log_level": "INFO"},
        "crawling": {
            "max_concurrent_crawls": 10,
            "chunk_size": 5000,
            "timeout_seconds": 30,
            "max_depth": 3,
            "user_agent": "TestBot/1.0",
        },
        "rag": {
            "similarity_threshold": 0.7,
            "max_results": 10,
            "embedding_dimensions": 1536,
        },
    }


@pytest.fixture
def valid_config_file(temp_config_file, sample_config_data):
    """Create a temporary config file with valid configuration."""
    with open(temp_config_file, "w") as f:
        toml.dump(sample_config_data, f)
    return temp_config_file


@pytest.fixture
def invalid_config_file(temp_config_file):
    """Create a temporary config file with invalid configuration."""
    invalid_data = {
        "openrouter": {
            "api_key": "",  # Invalid empty key
            "embedding_model": "text-embedding-3-small",
            "completion_model": "anthropic/claude-3.5-sonnet",
        },
        "supabase": {"url": "https://test.supabase.co", "key": "test_key"},
    }
    with open(temp_config_file, "w") as f:
        toml.dump(invalid_data, f)
    return temp_config_file


@pytest.fixture
def malformed_config_file(temp_config_file):
    """Create a temporary config file with malformed TOML."""
    with open(temp_config_file, "w") as f:
        f.write("invalid toml content [")
    return temp_config_file


@pytest.fixture
def test_urls():
    """Provide test URLs for crawling tests."""
    return [
        "https://example.com",
        "https://test.example.com/page1",
        "https://docs.example.com/api",
        "https://blog.example.com/post/123",
    ]


@pytest.fixture
def test_content():
    """Provide sample web content for testing."""
    return {
        "title": "Test Page",
        "content": "This is test content for crawling and RAG testing.",
        "url": "https://example.com/test",
        "metadata": {
            "author": "Test Author",
            "published": "2024-01-01",
            "tags": ["test", "example", "content"],
        },
    }


@pytest.fixture
def mock_environment_variables(monkeypatch):
    """Mock environment variables for testing."""
    env_vars = {
        "OPENROUTER_API_KEY": "env_test_key",
        "SUPABASE_URL": "https://env-test.supabase.co",
        "SUPABASE_KEY": "env_test_key",
        "SERVER_PORT": "8052",
        "SERVER_LOG_LEVEL": "DEBUG",
    }

    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)

    return env_vars


@pytest.fixture
def standard_env_vars(monkeypatch):
    """Standard environment variables used across config tests."""
    env_vars = {
        "OPENROUTER_API_KEY": "test_api_key",
        "SUPABASE_URL": "https://test.supabase.co",
        "SUPABASE_KEY": "test_supabase_key",
    }
    
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    
    return env_vars


@pytest.fixture
def mock_toml_config_data():
    """Standard TOML configuration data for testing."""
    return {
        "server": {"log_level": "DEBUG", "host": "127.0.0.1", "port": 9000},
        "openrouter": {
            "api_key": "test_api_key",
            "embedding_model": "text-embedding-3-small",
            "completion_model": "anthropic/claude-3.5-sonnet",
        },
        "supabase": {"url": "https://test.supabase.co", "key": "test_supabase_key"},
    }


@pytest.fixture 
def mock_crawler_config():
    """Standard crawler configuration for testing."""
    config = MagicMock()
    config.headless = True
    config.verbose = False
    config.javascript_enabled = True
    config.use_cache = False
    config.chunk_size = 1000
    config.chunk_overlap = 100
    config.timeout_seconds = 30
    return config


@pytest.fixture
def performance_thresholds():
    """Define performance thresholds for load testing."""
    return {
        "config_loading_ms": 100,  # Config loading should be under 100ms
        "request_response_ms": 1000,  # API requests should be under 1s
        "crawl_timeout_seconds": 30,  # Crawl operations should timeout at 30s
        "memory_usage_mb": 512,  # Memory usage should be under 512MB
    }


@pytest.fixture
def security_test_cases():
    """Provide security test cases for input validation."""
    return {
        "malicious_urls": [
            "javascript:alert('xss')",
            "data:text/html,<script>alert('xss')</script>",
            "file:///etc/passwd",
            "ftp://malicious.com",
        ],
        "sql_injection": [
            "'; DROP TABLE users; --",
            "' OR 1=1; --",
            "admin'--",
        ],
        "path_traversal": [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32\\config\\sam",
            "%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd",
        ],
        "command_injection": [
            "; rm -rf /",
            "| cat /etc/passwd",
            "`whoami`",
        ],
    }
