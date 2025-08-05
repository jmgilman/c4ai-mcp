# Crawl4AI MCP Server v2

A modern, high-performance Model Context Protocol (MCP) server providing web crawling and RAG capabilities for AI agents.

## 🚀 Features

- **Fast Web Crawling**: Async web crawling with intelligent content extraction
- **RAG Integration**: Vector search with Supabase PostgreSQL
- **OpenRouter Support**: Cost-effective LLM API integration
- **Plugin Architecture**: Extensible plugin system for easy tool addition
- **Modern Architecture**: Built with FastMCP, Pydantic, and async/await
- **Production Ready**: Docker containerization with secure configuration
- **Comprehensive Testing**: LLM-independent testing with live server validation

## 📋 Requirements

- Python 3.12+
- uv (Python package manager)
- Docker (for containerized deployment)
- Supabase account (for RAG database)
- OpenRouter API key (for embeddings and completions)

## 🛠️ Quick Start

### Development Setup

1. **Clone and navigate to the project**:
   ```bash
   cd mcpv2/
   ```

2. **Set up the development environment**:
   ```bash
   just setup
   ```

3. **Configure the application**:
   ```bash
   cp config/config.example.toml config/config.toml
   # Edit config/config.toml with your API keys and settings
   ```

4. **Start the development server**:
   ```bash
   just dev
   ```

### Docker Deployment

1. **Build the Docker image**:
   ```bash
   just docker-build
   ```

2. **Run the container**:
   ```bash
   just docker-run
   ```

## 📁 Project Structure

```
mcpv2/
├── src/                    # Main source code
│   ├── main.py            # Application entry point
│   ├── config.py          # Configuration management
│   ├── models.py          # Data models and schemas
│   ├── exceptions.py      # Custom exceptions
│   ├── mcp/              # MCP server implementation
│   │   ├── plugins/      # Plugin system
│   │   │   ├── base.py   # Plugin base interface
│   │   │   ├── registry.py # Plugin discovery & management
│   │   │   ├── crawling.py # Web crawling tools
│   │   │   ├── metrics.py  # Metrics & statistics tools
│   │   │   └── health.py   # Health check tools
│   │   ├── server.py     # MCP server core
│   │   └── tools.py      # Legacy tools (deprecated)
│   ├── crawling/          # Web crawling logic
│   ├── rag/              # RAG functionality
│   └── utils/            # Utility functions
├── tests/                 # Test suite
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   ├── load/             # Load tests
│   └── security/         # Security tests
├── docker/               # Docker configuration
├── config/               # Configuration files
├── scripts/              # Utility scripts
└── .ai/                  # AI development context
```

## 🔧 Development Commands

```bash
# Setup and installation
just setup              # Initialize development environment
just install-dev        # Install in development mode

# Testing
just test               # Run all tests
just test-cov           # Run tests with coverage
just test-file <file>   # Run specific test file

# Code quality
just format             # Format code with black and ruff
just lint               # Lint code with ruff and mypy
just quality            # Run all quality checks

# Development
just dev                # Start development server
just clean              # Clean build artifacts

# Docker
just docker-build       # Build Docker image
just docker-run         # Run Docker container
just docker-test        # Run tests in Docker

# Load testing
just load-test          # Run load tests

# Documentation
just docs               # Generate API documentation
```

## ⚙️ Configuration

The application uses TOML configuration files for easy setup and management. Copy `config/config.example.toml` to `config/config.toml` and update with your settings:

```toml
[openrouter]
api_key = "your_openrouter_api_key_here"
embedding_model = "text-embedding-3-small"

[supabase]
url = "your_supabase_url_here"
key = "your_supabase_key_here"

[server]
port = 8051
log_level = "INFO"

[crawling]
max_concurrent_crawls = 10
chunk_size = 5000
timeout_seconds = 30

[rag]
similarity_threshold = 0.7
max_results = 10
```

## 🔌 Plugin System

The server uses an extensible plugin architecture that makes adding new tools straightforward:

### Available Plugins

- **CrawlingPlugin**: Web page crawling tools (`crawl_single_page`, `crawl_multiple_pages`)
- **MetricsPlugin**: Statistics and monitoring tools (`get_crawl_metrics`, `get_enhanced_crawl_stats`, `clear_crawl_data`)
- **HealthPlugin**: Server health monitoring (`health_check`)

### Adding New Tools

Create a new plugin by extending the base plugin class:

```python
# src/mcp/plugins/my_plugin.py
from .base import MCPPlugin, ToolMetadata

class MyPlugin(MCPPlugin):
    @property
    def name(self) -> str:
        return "my_plugin"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    def get_tools(self) -> List[ToolMetadata]:
        return [
            ToolMetadata(
                name="my_tool",
                description="Description of my tool",
                parameters={"param": {"type": "string", "required": True}}
            )
        ]
    
    def register_tools(self, server: Any) -> None:
        @server.tool()
        async def my_tool(param: str) -> Dict[str, Any]:
            # Tool implementation
            return {"result": f"Processed: {param}"}
```

The plugin system automatically discovers and registers new plugins on server startup.

## 🧪 Testing

The project includes comprehensive testing:

- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end MCP protocol testing
- **Load Tests**: Performance validation under concurrent load
- **Security Tests**: Input validation and security boundary testing

Run tests with:
```bash
just test              # All tests
just test-cov          # With coverage report
just load-test         # Load testing
```

## 🐳 Docker

The project includes complete Docker support:

```bash
# Build and run
just docker-build
just docker-run

# Run tests in Docker
just docker-test
```

## 📚 API Documentation

Generate API documentation:
```bash
just docs
```

## 🤝 Contributing

1. Follow the development guidelines in `.ai/PLANNING.md`
2. Ensure all tests pass before submitting changes
3. Use the provided development commands for consistency
4. Update documentation as needed

## 📄 License

MIT License - see LICENSE file for details.

## 🔗 Related Projects

- [Crawl4AI](https://github.com/crawl4ai/crawl4ai) - Web crawling library
- [Model Context Protocol](https://modelcontextprotocol.io/) - MCP specification
- [Supabase](https://supabase.com/) - PostgreSQL database
- [OpenRouter](https://openrouter.ai/) - LLM API provider

---

**Note**: This is the v2 rewrite of the Crawl4AI MCP server, focusing on modern architecture, performance, and maintainability. The legacy implementation is preserved in the parent directory for reference. 