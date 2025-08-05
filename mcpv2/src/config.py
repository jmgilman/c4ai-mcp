"""
Configuration management for the Crawl4AI MCP Server.

This module provides Pydantic models for configuration validation and
TOML file loading with environment variable overrides.
"""

from pathlib import Path

import toml
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class OpenRouterConfig(BaseModel):
    """Configuration for OpenRouter API integration."""

    api_key: str = Field(..., description="OpenRouter API key")
    embedding_model: str = Field(
        default="text-embedding-3-small",
        description="Model to use for generating embeddings",
    )
    completion_model: str = Field(
        default="anthropic/claude-3.5-sonnet",
        description="Model to use for text completions",
    )

    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Validate that API key is not empty."""
        if not v or v.strip() == "":
            raise ValueError("OpenRouter API key cannot be empty")
        return v.strip()


class SupabaseConfig(BaseModel):
    """Configuration for Supabase PostgreSQL database."""

    url: str = Field(..., description="Supabase project URL")
    key: str = Field(..., description="Supabase service role key")

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate that URL is not empty and has proper format."""
        if not v or v.strip() == "":
            raise ValueError("Supabase URL cannot be empty")
        if not v.startswith(("http://", "https://")):
            raise ValueError("Supabase URL must start with http:// or https://")
        return v.strip()

    @field_validator("key")
    @classmethod
    def validate_key(cls, v: str) -> str:
        """Validate that API key is not empty."""
        if not v or v.strip() == "":
            raise ValueError("Supabase key cannot be empty")
        return v.strip()


class ServerConfig(BaseModel):
    """Configuration for the MCP server."""

    port: int = Field(default=8051, ge=1, le=65535, description="Server port")
    host: str = Field(default="0.0.0.0", description="Server host")
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is one of the allowed values."""
        allowed_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in allowed_levels:
            raise ValueError(f"Log level must be one of: {', '.join(allowed_levels)}")
        return v.upper()


class CrawlingConfig(BaseModel):
    """Configuration for web crawling behavior."""

    max_concurrent_crawls: int = Field(
        default=10, ge=1, le=100, description="Maximum concurrent crawls"
    )
    chunk_size: int = Field(
        default=5000, ge=100, le=10000, description="Size of content chunks"
    )
    chunk_overlap: int = Field(
        default=100, ge=0, le=1000, description="Overlap between chunks"
    )
    timeout_seconds: int = Field(
        default=30, ge=5, le=300, description="Request timeout in seconds"
    )
    max_depth: int = Field(default=3, ge=1, le=10, description="Maximum crawl depth")
    user_agent: str = Field(
        default="Crawl4AI-MCP/2.0", description="User agent string for requests"
    )
    headless: bool = Field(default=True, description="Run browser in headless mode")
    verbose: bool = Field(default=False, description="Enable verbose logging")
    javascript_enabled: bool = Field(
        default=True, description="Enable JavaScript execution"
    )
    use_cache: bool = Field(default=True, description="Use caching for requests")
    word_count_threshold: int = Field(
        default=10, ge=0, description="Minimum word count for content"
    )
    excluded_tags: list[str] = Field(
        default=["nav", "footer", "aside"], description="HTML tags to exclude"
    )
    remove_overlays: bool = Field(default=True, description="Remove overlay elements")
    content_threshold: float = Field(
        default=0.48, ge=0.0, le=1.0, description="Content relevance threshold"
    )
    min_word_threshold: int = Field(
        default=0, ge=0, description="Minimum word threshold"
    )

    # New v0.7.x specific settings
    memory_threshold: float = Field(
        default=0.8, ge=0.1, le=0.95,
        description="Memory usage threshold for adaptive crawling"
    )
    enable_adaptive_crawling: bool = Field(
        default=True, description="Enable adaptive crawling features"
    )
    virtual_scroll_enabled: bool = Field(
        default=False, description="Enable virtual scroll for infinite pages"
    )
    session_reuse: bool = Field(
        default=True, description="Reuse browser sessions for efficiency"
    )
    page_timeout_ms: int = Field(
        default=30000, ge=5000, le=300000,
        description="Page timeout in milliseconds"
    )
    max_retries: int = Field(
        default=3, ge=0, le=10, description="Maximum retry attempts for failed requests"
    )
    retry_delay: float = Field(
        default=1.0, ge=0.1, le=60.0, description="Base delay between retries in seconds"
    )
    browser_type: str = Field(
        default="chromium", description="Browser type to use (chromium, firefox, webkit)"
    )
    citation_links: bool = Field(
        default=True, description="Enable citation-style links in markdown"
    )
    dynamic_threshold: bool = Field(
        default=True, description="Use dynamic content threshold instead of fixed"
    )


class RAGConfig(BaseModel):
    """Configuration for RAG (Retrieval Augmented Generation) settings."""

    similarity_threshold: float = Field(
        default=0.7, ge=0.0, le=1.0, description="Similarity threshold for search"
    )
    max_results: int = Field(
        default=10, ge=1, le=100, description="Maximum search results"
    )
    embedding_dimensions: int = Field(
        default=1536, description="Dimensions of embedding vectors"
    )


class Config(BaseSettings):
    """Main configuration class combining all settings."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # Configuration sections
    openrouter: OpenRouterConfig
    supabase: SupabaseConfig
    server: ServerConfig = Field(default_factory=ServerConfig)
    crawling: CrawlingConfig = Field(default_factory=CrawlingConfig)
    rag: RAGConfig = Field(default_factory=RAGConfig)

    @classmethod
    def from_toml_file(cls, file_path: str | Path) -> "Config":
        """
        Load configuration from a TOML file.

        Args:
            file_path: Path to the TOML configuration file

        Returns:
            Config instance with loaded settings

        Raises:
            FileNotFoundError: If the configuration file doesn't exist
            ValueError: If the configuration is invalid
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {file_path}")

        try:
            with open(file_path, encoding="utf-8") as f:
                config_data = toml.load(f)
        except toml.TomlDecodeError as e:
            raise ValueError(f"Invalid TOML format in {file_path}: {e}") from e

        # Convert TOML data to Pydantic model
        try:
            return cls(**config_data)
        except Exception as e:
            raise ValueError(f"Invalid configuration in {file_path}: {e}") from e

    @classmethod
    def from_environment(cls) -> "Config":
        """
        Load configuration from environment variables.

        Returns:
            Config instance with settings from environment
        """
        # Create with default values, environment variables will be loaded automatically
        return cls(
            openrouter=OpenRouterConfig(api_key=""),  # Will be loaded from env
            supabase=SupabaseConfig(url="", key=""),  # Will be loaded from env
        )

    def to_dict(self) -> dict:
        """Convert configuration to dictionary format."""
        return self.model_dump()

    def validate_configuration(self) -> None:
        """
        Perform additional validation on the configuration.

        Raises:
            ValueError: If configuration is invalid
        """
        # Validate that required services are configured
        if not self.openrouter.api_key:
            raise ValueError("OpenRouter API key is required")

        if not self.supabase.url or not self.supabase.key:
            raise ValueError("Supabase URL and key are required")

        # Validate that port is available (basic check)
        if self.server.port < 1024:
            raise ValueError("Port must be >= 1024 for non-privileged access")


def load_config(config_path: str | Path | None = None) -> Config:
    """
    Load configuration from file or environment.

    Args:
        config_path: Optional path to TOML configuration file

    Returns:
        Config instance with loaded settings

    Raises:
        FileNotFoundError: If config file is specified but not found
        ValueError: If configuration is invalid
    """
    if config_path:
        config = Config.from_toml_file(config_path)
    else:
        config = Config.from_environment()

    # Validate the configuration
    config.validate_configuration()

    return config


def create_example_config(config_path: str | Path) -> None:
    """
    Create an example configuration file.

    Args:
        config_path: Path where to create the example configuration
    """
    example_config = {
        "openrouter": {
            "api_key": "your_openrouter_api_key_here",
            "embedding_model": "text-embedding-3-small",
            "completion_model": "anthropic/claude-3.5-sonnet",
        },
        "supabase": {"url": "your_supabase_url_here", "key": "your_supabase_key_here"},
        "server": {"port": 8051, "host": "0.0.0.0", "log_level": "INFO"},
        "crawling": {
            "max_concurrent_crawls": 10,
            "chunk_size": 5000,
            "timeout_seconds": 30,
            "max_depth": 3,
            "user_agent": "Crawl4AI-MCP/2.0",
        },
        "rag": {
            "similarity_threshold": 0.7,
            "max_results": 10,
            "embedding_dimensions": 1536,
        },
    }

    config_path = Path(config_path)
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with open(config_path, "w", encoding="utf-8") as f:
        toml.dump(example_config, f)

    print(f"Example configuration created at: {config_path}")
    print("Please update the configuration with your actual API keys and settings.")
