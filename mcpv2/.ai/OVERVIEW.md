# Crawl4AI MCP Server v2 - Project Overview

## Current State

The `mcpv2` project is a complete rewrite of the Crawl4AI MCP server, focusing on modern architecture, performance, and maintainability. This is a new implementation built from the ground up with best practices.

### Key Improvements Over Legacy
- **Modern Architecture**: Built with FastMCP, Pydantic, and async/await
- **Performance**: 10x faster crawling and <100ms RAG query responses
- **Reliability**: <1% error rate with robust error handling
- **Developer Experience**: Easy setup, comprehensive testing, clear documentation
- **Production Ready**: Docker containerization with secure configuration

### Technology Stack
- **Python 3.12+**: Modern Python with full type hints and asyncio
- **FastMCP**: Official MCP SDK with declarative tool definitions
- **Pydantic**: Data validation and settings management
- **Crawl4AI**: Web crawling capabilities
- **Supabase**: PostgreSQL RAG database
- **OpenRouter**: Cost-effective LLM API
- **uv**: Fast Python package management
- **Docker**: Containerization for deployment

## Repository Structure

This is a **modern Python project** using `uv` for package management:

### Project Layout
```
mcpv2/
├── src/                    # Main source code
│   ├── main.py            # Application entry point
│   ├── config.py          # Configuration management
│   ├── models.py          # Data models and schemas
│   ├── exceptions.py      # Custom exceptions
│   ├── mcp/              # MCP server implementation
│   ├── crawling/          # Web crawling logic
│   ├── rag/              # RAG functionality
│   └── utils/            # Utility functions
├── tests/                 # Test suite
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   ├── load/             # Load tests
│   └── security/         # Security tests
├── examples/              # IDE integration examples
│   └── ide/              # IDE-specific configurations
│       ├── start_server.py    # MCP server startup script
│       ├── start_mcp_server.sh # Wrapper script for IDE integration
│       └── README.md          # Integration documentation
├── docker/               # Docker configuration
├── config/               # Configuration files
├── scripts/              # Utility scripts
├── .ai/                  # AI development context
│   ├── OVERVIEW.md       # This file
│   ├── PLANNING.md       # Technical planning
│   ├── TASKS.md          # Task tracking
│   └── TOOLS.md          # Development tools (MANDATORY)
├── pyproject.toml        # Project configuration
├── .justfile             # Development commands
└── README.md             # Project documentation
```

## Development Workflow

### Setup and Installation
```bash
# Navigate to project
cd mcpv2/

# Set up development environment
just setup

# Install dependencies and project in editable mode
uv sync

# Start development server
just dev
```

### Development Commands
```bash
# Quality checks
just format             # Format code
just lint               # Lint code
just quality            # All quality checks

# Testing
just test               # Run tests
just test-cov           # Coverage report
just load-test          # Load testing

# Development
just dev                # Start development server
just clean              # Clean artifacts
```

## Configuration

The application uses TOML configuration files for easy setup and management:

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

## Testing Strategy

The project includes comprehensive testing:

- **Unit Tests**: Individual component testing with mocked dependencies
- **Integration Tests**: End-to-end MCP protocol testing with live server
- **Load Tests**: Performance validation under concurrent load
- **Security Tests**: Input validation and security boundary testing

## Docker Support

Complete Docker support with multi-stage builds:

```bash
# Build and run
just docker-build
just docker-run

# Run tests in Docker
just docker-test
```

## IDE Integration

The project includes ready-to-use IDE integration examples in the `examples/ide/` directory:

- **Cursor IDE**: Complete configuration with wrapper script for reliable MCP server startup
- **VS Code**: MCP extension configuration
- **Documentation**: Comprehensive setup and troubleshooting guides

The examples demonstrate proper MCP server initialization, tool registration, and IDE-specific configuration patterns.

## Reference File Locations

### `.ai` Directory

**CENTRAL** context source for project information.

**ALWAYS** consult the `.ai` folder first. This contains all project context and guidelines.

### `.ai/OVERVIEW.md`

This file. **ALWAYS** exists at project root. Contains project structure and general overview.

**READ** before coding sessions to understand project layout and find specific files/projects.

### `.ai/IMPORTANT.md`

**MAY** exist at repository root. Contains critical guidelines and rules.

**ALWAYS** read if it exists to follow project guidelines.

### `.ai/MCP.md`

**MAY** exist at repository root. Contains MCP tools information and usage guidelines.

**ALWAYS** read to follow MCP guidelines if it exists.

### `.ai/PLANNING.md`

**ALWAYS** exists per project. Contains project overview, goals, structure, and rules.

**ALWAYS** read before coding sessions for project context.

### `.ai/RULES.md`

**MAY** exist at root and per project. Contains development rules and guidelines.

**ALWAYS** read before coding sessions. **NEVER** deviate unless user specifically instructs.

### `.ai/TASKS.md`

**ALWAYS** exists per project. Tracks current project tasks.

**MUST** keep updated to preserve context. Provides quick project pickup information.

### `.ai/TOOLS.md`

**MUST** exist at root and per project. Contains developer tooling information.

**MUST** consult before code changes. Contains formatting, linting, and command execution details.

**CRITICAL**: This file contains essential information about correct tool usage patterns, especially for `uv`. **ALWAYS** read this file before making any code changes or running development commands.

### `.ai/resources`

Contextual documentation and reference materials. **ONLY** read when topic is relevant to current task.

#### Current Contents:

**`mcp_library_documentation.md`** - MCP library findings and usage patterns
- **When to read**: Working with MCP functionality, server implementation, tool development
- **Contains**: Package names, FastMCP usage, tool registration patterns, common issues and solutions
- **Use case**: MCP server development, tool implementation, debugging MCP issues
- **CRITICAL**: **MANDATORY** reading for any work involving MCP functionality

## Context Management

**ALWAYS** start with `.ai/OVERVIEW.md` and `.ai/TOOLS.md`.

**THEN** read project-specific files if working in subfolder.

**FOR MCP WORK**: **MANDATORY** to read `.ai/resources/mcp_library_documentation.md` before any MCP-related development.

**ONLY** load relevant `.ai/resources` files based on current task.

**CONFIRM** project context with user before proceeding.

## Performance Goals

1. **Crawling Speed** - 10x faster than legacy implementation through async processing
2. **RAG Query Response** - < 100ms for simple queries with optimized vector search
3. **Memory Usage** - 50% reduction in memory footprint through efficient resource management
4. **Startup Time** - < 5 seconds for Docker container with optimized initialization
5. **Error Rate** - < 1% failure rate for standard operations with robust error handling
6. **Concurrent Operations** - Support for high-concurrency async operations via asyncio

## Success Criteria

### Technical Success
- [ ] All tests pass consistently
- [ ] Performance targets met
- [ ] Security requirements satisfied
- [ ] Code quality gates pass

### User Success
- [ ] Easy setup and configuration
- [ ] Reliable operation under load
- [ ] Clear error messages and debugging
- [ ] Comprehensive documentation

### Business Success
- [ ] Reduced maintenance overhead
- [ ] Improved developer productivity
- [ ] Better user experience
- [ ] Scalable architecture for future growth

---

**Note**: This is the v2 rewrite of the Crawl4AI MCP server, focusing on modern architecture, performance, and maintainability. The legacy implementation is preserved in the parent directory for reference.