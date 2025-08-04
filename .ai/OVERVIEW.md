# Crawl4AI MCP Server - Project Overview

## Current State

The `crawl4ai-mcp` project is a Model Context Protocol (MCP) server providing web crawling and RAG capabilities for AI agents. The current implementation has significant issues requiring a complete rewrite.

### Current Problems
- **Extremely buggy and inconsistent** - Numerous reliability issues
- **Hard to diagnose** - Complex error handling and debugging challenges
- **Over-engineered** - Neo4j knowledge graph features add complexity without clear value
- **Direct OpenAI dependency** - Uses OpenAI instead of cost-effective alternatives
- **Poor performance** - Not optimized for speed and efficiency
- **Monolithic structure** - Single large Python file (1858 lines) difficult to maintain

### Current Architecture
- **Main file**: `src/crawl4ai_mcp.py` (1858 lines)
- **Dependencies**: crawl4ai, mcp, supabase, openai, neo4j, playwright, sentence-transformers
- **Features**: Web crawling, RAG, Neo4j knowledge graphs, AI hallucination detection
- **Database**: Supabase (PostgreSQL) for RAG storage
- **Containerization**: Docker with Neo4j included

## Rewrite Vision

### Core Principles
1. **Modern** - Latest Python practices, async/await, type hints, modern libraries
2. **Lightweight** - Remove unnecessary dependencies and features
3. **Extremely optimized for speed** - Focus on performance and efficiency
4. **Python best practices** - Follow PEP 8, proper error handling, clean architecture
5. **Easily configurable** - Simple configuration management
6. **Complete Docker setup** - Production-ready containerization
7. **Well organized file structure** - Modular design with no files over 500 lines

### Key Changes

#### What We're Keeping
- **SQL Schema** - Must preserve existing Supabase PostgreSQL schema
- **PostgreSQL Provider** - Continue using Supabase as the RAG database
- **Core MCP functionality** - Web crawling and RAG querying capabilities
- **Docker support** - Complete containerization setup

#### What We're Removing
- **Neo4j knowledge graphs** - Complete removal of Neo4j and related features
- **AI hallucination detection** - Remove complex validation features
- **Direct OpenAI support** - Replace with OpenRouter for better pricing and performance
- **Repository parsing** - Remove GitHub repository analysis features
- **Complex error handling** - Simplify error management

#### What We're Improving
- **Official MCP SDK Foundation** - Use the canonical `modelcontextprotocol/python-sdk` with FastMCP interface
- **OpenRouter Integration** - Use OpenRouter for competitive pricing and fast responses
- **Modular Architecture** - Split into focused modules (crawling, RAG, MCP tools)
- **Performance Optimization** - Async processing with asyncio, connection pooling, caching
- **Configuration Management** - Environment-based configuration with Pydantic validation
- **Error Handling** - Clear, actionable error messages with structured logging
- **Testing** - Comprehensive test coverage with async support
- **Documentation** - Clear setup and usage instructions

### New Architecture

```
crawl4ai-mcp/                    # Root repository (existing code preserved)
├── mcpv2/                      # New implementation folder
│   ├── src/
│   │   ├── __init__.py
│   │   ├── main.py             # MCP server entry point with FastMCP
│   │   ├── config.py           # Configuration management with Pydantic
│   │   ├── models.py           # Data models and schemas
│   │   ├── exceptions.py       # Custom exceptions
│   │   ├── mcp/
│   │   │   ├── __init__.py
│   │   │   ├── server.py       # FastMCP server setup
│   │   │   └── tools.py        # MCP tool implementations with decorators
│   │   ├── crawling/
│   │   │   ├── __init__.py
│   │   │   ├── crawler.py      # Web crawling logic
│   │   │   ├── chunking.py     # Content chunking strategies
│   │   │   └── processors.py   # Content processing
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── client.py       # Supabase client wrapper
│   │   │   ├── embeddings.py   # Embedding generation via OpenRouter
│   │   │   ├── search.py       # RAG search functionality
│   │   │   └── storage.py      # Document storage
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── logging.py      # Structured logging configuration
│   │       └── helpers.py      # Utility functions
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── unit/
│   │   │   ├── __init__.py
│   │   │   ├── test_crawling.py
│   │   │   ├── test_rag.py
│   │   │   └── test_mcp.py
│   │   ├── integration/
│   │   │   ├── __init__.py
│   │   │   ├── test_mcp_protocol.py
│   │   │   ├── test_tools.py
│   │   │   ├── test_configuration.py
│   │   │   └── test_rag_pipeline.py
│   │   ├── load/
│   │   │   ├── __init__.py
│   │   │   ├── test_concurrent_requests.py
│   │   │   └── test_stress.py
│   │   └── security/
│   │       ├── __init__.py
│   │       └── test_input_validation.py
│   ├── docker/
│   │   ├── Dockerfile
│   │   ├── Dockerfile.test
│   │   ├── Dockerfile.load-test
│   │   └── docker-compose.yml
│   ├── config/
│   │   ├── .gitignore
│   │   ├── config.toml
│   │   └── config.example.toml
│   ├── scripts/
│   │   ├── setup.sh
│   │   └── validate_setup.py
│   ├── .justfile
│   ├── pyproject.toml
│   ├── README.md
│   └── .ai/
│       ├── OVERVIEW.md         # This file
│       ├── PLANNING.md         # Detailed planning (to be created)
│       └── TASKS.md            # Task tracking (to be created)
├── src/                        # Legacy code (preserved, not modified)
├── knowledge_graphs/           # Legacy code (preserved, not modified)
├── neo4j/                      # Legacy code (preserved, not modified)
├── docker-compose.yml          # Legacy code (preserved, not modified)
├── pyproject.toml              # Legacy code (preserved, not modified)
└── README.md                   # Legacy documentation (preserved, not modified)
```

### Technology Stack

#### Core Dependencies
- **Python 3.12+** - Modern Python with full type hints and asyncio support
- **uv** - Fast Python package manager and project management
- **modelcontextprotocol/python-sdk** - Official MCP SDK with FastMCP interface
- **Crawl4AI** - Web crawling capabilities
- **Supabase** - PostgreSQL RAG database
- **OpenRouter** - LLM API for embeddings and completions
- **Pydantic** - Data validation and settings management
- **httpx** - Modern async HTTP client for API calls
- **Pytest** - Testing framework with async support
- **Docker** - Containerization for build and delivery

#### Build & Development Tools
- **uv** - Primary Python package manager and project management
- **Docker** - Containerization for consistent build and delivery
- **Just (justfile)** - Task runner for development and deployment scripts
- **Bash** - System-level scripting and automation

#### Removed Dependencies
- **Neo4j** - No longer needed
- **OpenAI** - Replaced with OpenRouter
- **Playwright** - Handled by Crawl4AI
- **Sentence-transformers** - Will use OpenRouter embeddings

### Configuration

The application uses a **TOML configuration file** for easy user onboarding and comprehensive settings management:

#### **Configuration File Structure**
```toml
# config.toml - Main configuration file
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

#### **Secure Configuration Management**
- **Protected Configuration Location**: Configuration files stored in `./config/` directory with `.gitignore` protection
- **Docker Compose Secrets Integration**: Configuration files mounted as secrets within containers
- **Pydantic Validation**: All configuration values validated against schemas on startup
- **Security**: Sensitive data never exposed in environment variables or process lists

### MCP Foundation Strategy

We use the **official `modelcontextprotocol/python-sdk` with FastMCP interface** because:

- **Official Support**: Maintained by Anthropic and the open-source community
- **Complete Implementation**: Full MCP specification support with all primitives
- **Superior Developer Experience**: Declarative decorator-based API (`@mcp.tool()`) for clean, minimal boilerplate
- **Production-Ready**: Native asyncio support for high-performance I/O-bound operations
- **Strong Ecosystem**: First-class Pydantic integration for data validation and schema generation

### Security & Data Protection

#### **Security Best Practices**
- **Principle of Least Privilege**: Each component has minimal required permissions
- **Input Validation**: Rigorous validation of all incoming data using Pydantic schemas
- **Structured Logging**: Sensitive data is never logged, with comprehensive audit trails
- **Transport Security**: All external communications use TLS encryption
- **Resource Isolation**: Containerized deployment provides process and network isolation

#### **Data Protection Measures**
- **Encryption at Rest**: Database connections use encrypted connections
- **Encryption in Transit**: All API calls use HTTPS/TLS
- **Access Control**: Role-based access control for different operations
- **Audit Logging**: Comprehensive logging of all operations for security monitoring

### Performance Goals

1. **Crawling Speed** - 10x faster than current implementation through async processing
2. **RAG Query Response** - < 100ms for simple queries with optimized vector search
3. **Memory Usage** - 50% reduction in memory footprint through efficient resource management
4. **Startup Time** - < 5 seconds for Docker container with optimized initialization
5. **Error Rate** - < 1% failure rate for standard operations with robust error handling
6. **Concurrent Operations** - Support for high-concurrency async operations via asyncio

### Testing Strategy

We implement a comprehensive testing strategy that validates the MCP server without requiring an LLM:

#### **LLM-Independent Testing**
- **Direct MCP Protocol Testing**: Test MCP tools directly using the JSON-RPC protocol
- **Mock LLM Responses**: Simulate LLM interactions without requiring actual LLM calls
- **Protocol Validation**: Verify MCP protocol compliance and error handling
- **Tool Functionality**: Test each MCP tool independently with various inputs and edge cases
- **RAG Pipeline Validation**: Test complete RAG workflow from crawling to search with live PostgreSQL

#### **Integration Testing with Live Server**
- **Docker Compose Test Environment**: All tests run against the live MCP server in Docker Compose
- **Test Container Image**: Dedicated test container that runs comprehensive integration tests
- **Automated Test Suite**: Complete test coverage including unit, integration, and load testing
- **Test Reports**: Detailed reports generated from within the Docker Compose environment
- **Live Database Testing**: RAG tests use live PostgreSQL container for end-to-end validation

#### **Load Testing Framework**
- **Concurrent Request Testing**: Validate server performance under high load
- **Stress Testing**: Test server behavior at maximum capacity
- **Performance Metrics**: Measure response times, throughput, and error rates
- **Resource Monitoring**: Track memory usage, CPU utilization, and connection handling

#### **Test Architecture**
```yaml
# docker-compose.yml test services
services:
  mcp-server:
    # Main MCP server under test

  test-postgresql:
    image: postgres:15
    environment:
      - POSTGRES_DB=test_rag
      - POSTGRES_USER=test_user
      - POSTGRES_PASSWORD=test_password
    volumes:
      - test_postgres_data:/var/lib/postgresql/data
    ports:
      - "5433:5432"

  test-runner:
    image: mcpv2-test:latest
    depends_on:
      - mcp-server
      - test-postgresql
    environment:
      - MCP_SERVER_URL=http://mcp-server:8051
      - TEST_MODE=integration
      - TEST_DATABASE_URL=postgresql://test_user:test_password@test-postgresql:5432/test_rag
    volumes:
      - ./test-results:/app/test-results
    command: ["python", "-m", "pytest", "--html=test-results/report.html"]

  load-tester:
    image: mcpv2-load-test:latest
    depends_on:
      - mcp-server
    environment:
      - MCP_SERVER_URL=http://mcp-server:8051
      - CONCURRENT_USERS=100
      - TEST_DURATION=300
    volumes:
      - ./load-test-results:/app/results

volumes:
  test_postgres_data:
```

#### **Test Categories**
1. **Unit Tests**: Individual component testing with mocked dependencies
2. **Integration Tests**: End-to-end MCP tool testing with live server
3. **Protocol Tests**: MCP protocol compliance and error handling
4. **Load Tests**: Performance validation under concurrent load
5. **Security Tests**: Input validation and security boundary testing
6. **Configuration Tests**: TOML configuration validation and error handling
7. **RAG Tests**: Full RAG pipeline testing with live PostgreSQL database

### Migration Strategy

1. **Schema Preservation** - Ensure existing Supabase schema remains compatible
2. **Data Migration** - Preserve all existing crawled content and embeddings
3. **API Compatibility** - Maintain same MCP tool interfaces
4. **Gradual Rollout** - Test with subset of users before full deployment

## Repository Structure

This is a **dual-project** repository containing both the legacy implementation and the new `mcpv2` rewrite:

### Repository Layout
- **Root Level**: Contains legacy code and documentation (preserved, not modified)
- **`mcpv2/` Folder**: Contains the complete new implementation with modern architecture
- **Legacy Preservation**: All existing files remain untouched for reference and comparison

### Development Workflow
- **uv** handles Python environment and dependency management within `mcpv2/`
- **Docker** provides consistent build and deployment environments with secure secrets management
- **Just (justfile)** automates common development tasks (testing, building, deployment)
- **Bash scripts** handle system-level operations and setup procedures
- **FastMCP** provides declarative tool definitions with `@mcp.tool()` decorators
- **Pydantic** ensures type safety and runtime validation throughout the codebase
- **Docker Compose Secrets** provides secure credential management through TOML configuration files
- **Legacy Reference**: Old code can be studied for ideas but bad practices are avoided
- **Comprehensive Testing**: LLM-independent testing with live server validation and load testing

### **MANDATORY Quality Assurance Requirements**

**CRITICAL**: After making ANY changes to the code, the following checks MUST be run and ALL must pass before continuing ANY work:

1. **Linting and Formatting**:
   ```bash
   cd mcpv2
   just lint
   just format
   ```
   - All linting errors must be fixed
   - All formatting issues must be resolved
   - No exceptions allowed

2. **All Tests**:
   ```bash
   cd mcpv2
   just test-all
   ```
   - All unit tests must pass
   - All integration tests must pass
   - All tests must be green before proceeding

3. **Type Checking**:
   ```bash
   cd mcpv2
   just type-check
   ```
   - All type checking must pass
   - No mypy errors allowed

**NO EXCEPTIONS**: These checks are mandatory and non-negotiable. Code quality and test coverage are paramount to the success of this project. Any work that doesn't pass these checks is incomplete and must be fixed before proceeding.

## Next Steps

1. **Review this OVERVIEW** - Confirm approach and requirements
2. **Create PLANNING.md** - Detailed technical planning and architecture
3. **Create TASKS.md** - Break down implementation into manageable tasks
4. **Begin Implementation** - Start with core infrastructure and basic MCP server