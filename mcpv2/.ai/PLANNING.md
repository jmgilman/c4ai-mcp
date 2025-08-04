# Crawl4AI MCP Server v2 - Technical Planning

## 🎯 Project Goals

### Primary Objectives
1. **Modern Architecture**: Replace legacy implementation with clean, maintainable code
2. **Performance**: 10x faster crawling and <100ms RAG query responses
3. **Reliability**: <1% error rate with robust error handling
4. **Developer Experience**: Easy setup, comprehensive testing, clear documentation
5. **Production Ready**: Docker containerization with secure configuration

### Success Metrics
- **Performance**: 10x faster crawling, <100ms RAG queries, <5s startup time
- **Reliability**: <1% error rate, comprehensive error handling
- **Maintainability**: No files >500 lines, modular architecture
- **Test Coverage**: >80% coverage with LLM-independent testing

## 🏗️ Architecture Overview

### Core Principles
1. **Async-First**: All I/O operations use asyncio for performance
2. **Type Safety**: Full type hints with Pydantic validation
3. **Modular Design**: Clear separation of concerns with focused modules
4. **Configuration-Driven**: TOML-based configuration with validation
5. **Test-Driven**: Comprehensive testing with live server validation

### Technology Stack
- **Python 3.12+**: Modern Python with full type hints and asyncio
- **FastMCP**: Official MCP SDK with declarative tool definitions
- **Pydantic**: Data validation and settings management
- **Crawl4AI**: Web crawling capabilities
- **Supabase**: PostgreSQL RAG database
- **OpenRouter**: Cost-effective LLM API
- **uv**: Fast Python package management
- **Docker**: Containerization for deployment

## 📁 Module Architecture

### `src/main.py` - Application Entry Point
- **Purpose**: Initialize and start the MCP server
- **Responsibilities**: Configuration loading, server startup, graceful shutdown
- **Dependencies**: config, mcp.server, utils.logging

### `src/config.py` - Configuration Management
- **Purpose**: Load and validate application configuration
- **Responsibilities**: TOML file loading, Pydantic validation, environment overrides
- **Dependencies**: pydantic, toml

### `src/models.py` - Data Models
- **Purpose**: Define data structures and schemas
- **Responsibilities**: Pydantic models for requests, responses, configuration
- **Dependencies**: pydantic

### `src/exceptions.py` - Custom Exceptions
- **Purpose**: Define application-specific exceptions
- **Responsibilities**: Error hierarchy, error codes, user-friendly messages
- **Dependencies**: None

### `src/mcp/` - MCP Server Implementation
- **Purpose**: MCP protocol implementation and tool definitions
- **Responsibilities**: FastMCP server setup, tool registration, protocol handling
- **Dependencies**: modelcontextprotocol, pydantic

### `src/crawling/` - Web Crawling Logic
- **Purpose**: Web crawling and content extraction
- **Responsibilities**: Async crawling, content processing, chunking
- **Dependencies**: crawl4ai, httpx, asyncio

### `src/rag/` - RAG Functionality
- **Purpose**: Vector search and document storage
- **Responsibilities**: Embedding generation, vector search, document storage
- **Dependencies**: supabase, openai (for OpenRouter), pydantic

### `src/utils/` - Utility Functions
- **Purpose**: Shared utilities and helpers
- **Responsibilities**: Logging, HTTP clients, common functions
- **Dependencies**: structlog, httpx

## 🔧 Configuration Strategy

### TOML Configuration Structure
```toml
[openrouter]
api_key = "your_openrouter_api_key_here"
embedding_model = "text-embedding-3-small"
completion_model = "anthropic/claude-3.5-sonnet"

[supabase]
url = "your_supabase_url_here"
key = "your_supabase_key_here"

[server]
port = 8051
log_level = "INFO"
host = "0.0.0.0"

[crawling]
max_concurrent_crawls = 10
chunk_size = 5000
timeout_seconds = 30
max_depth = 3
user_agent = "Crawl4AI-MCP/2.0"

[rag]
similarity_threshold = 0.7
max_results = 10
embedding_dimensions = 1536
```

### Security Considerations
- **Protected Configuration**: Files in `config/` directory with `.gitignore`
- **Docker Secrets**: Configuration mounted as secrets in containers
- **Environment Overrides**: Support for environment variable overrides
- **Validation**: All configuration validated with Pydantic schemas

## 🧪 Testing Strategy

### Test Architecture
1. **Unit Tests**: Individual component testing with mocked dependencies
2. **Integration Tests**: End-to-end MCP protocol testing with live server
3. **Load Tests**: Performance validation under concurrent load
4. **Security Tests**: Input validation and security boundary testing

### LLM-Independent Testing
- **Direct MCP Protocol Testing**: Test tools using JSON-RPC protocol
- **Mock LLM Responses**: Simulate LLM interactions without actual calls
- **Live Server Validation**: All tests run against actual MCP server
- **Database Testing**: RAG tests use live PostgreSQL container

### Test Categories
```python
# Unit Tests
tests/unit/test_config.py      # Configuration validation
tests/unit/test_crawling.py    # Crawling logic
tests/unit/test_rag.py         # RAG functionality
tests/unit/test_mcp.py         # MCP tool implementations

# Integration Tests
tests/integration/test_mcp_protocol.py    # MCP protocol compliance
tests/integration/test_tools.py           # Tool functionality
tests/integration/test_rag_pipeline.py    # End-to-end RAG workflow

# Load Tests
tests/load/test_concurrent_requests.py    # Concurrent request handling
tests/load/test_stress.py                 # Stress testing

# Security Tests
tests/security/test_input_validation.py   # Input validation
```

## 🐳 Docker Strategy

### Multi-Stage Builds
```dockerfile
# Development stage
FROM python:3.12-slim as dev
# Development dependencies and testing

# Production stage
FROM python:3.12-slim as prod
# Production-optimized image
```

### Docker Compose Services
```yaml
services:
  mcp-server:
    build: .
    ports:
      - "8051:8051"
    secrets:
      - config.toml
    environment:
      - PYTHONPATH=/app

  test-postgresql:
    image: postgres:15
    environment:
      - POSTGRES_DB=test_rag
    ports:
      - "5433:5432"

  test-runner:
    build:
      context: .
      dockerfile: docker/Dockerfile.test
    depends_on:
      - mcp-server
      - test-postgresql
```

## 📊 Performance Targets

### Crawling Performance
- **Speed**: 10x faster than legacy implementation
- **Concurrency**: Support for 100+ concurrent crawls
- **Memory**: 50% reduction in memory usage
- **Error Rate**: <1% failure rate

### RAG Performance
- **Query Response**: <100ms for simple queries
- **Vector Search**: Optimized PostgreSQL vector operations
- **Embedding Generation**: Async batch processing
- **Storage**: Efficient document chunking and indexing

### Server Performance
- **Startup Time**: <5 seconds for Docker container
- **Memory Usage**: <512MB for typical workloads
- **Concurrent Connections**: Support for 1000+ concurrent MCP connections
- **Error Handling**: Graceful degradation under load

## 🔄 Development Workflow

### Code Quality Gates
1. **Type Safety**: All code must pass mypy checks
2. **Code Style**: Black formatting and ruff linting
3. **Test Coverage**: >80% coverage required
4. **Security**: Security checks must pass
5. **Performance**: Load tests must pass

### Development Commands
```bash
# Setup
just setup              # Initialize environment
just install-dev        # Install in development mode

# Quality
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

## 🚀 Deployment Strategy

### Development Deployment
1. **Local Development**: `just dev` for development server
2. **Docker Development**: `just docker-run` for containerized development
3. **Testing**: `just docker-test` for comprehensive testing

### Production Deployment
1. **Docker Build**: `just docker-build` for production image
2. **Configuration**: Mount configuration as Docker secrets
3. **Health Checks**: Built-in health check endpoints
4. **Monitoring**: Structured logging for monitoring

## 📈 Monitoring and Observability

### Logging Strategy
- **Structured Logging**: JSON-formatted logs with correlation IDs
- **Log Levels**: Configurable log levels per component
- **Performance Metrics**: Built-in performance monitoring
- **Error Tracking**: Comprehensive error reporting

### Health Checks
- **Server Health**: `/health` endpoint for basic health
- **Database Health**: Connection pool health monitoring
- **API Health**: External API connectivity checks
- **Performance Metrics**: Response time and throughput monitoring

## 🔒 Security Considerations

### Input Validation
- **URL Validation**: Strict URL format validation
- **Content Validation**: Sanitize and validate crawled content
- **API Key Security**: Secure storage and transmission of API keys
- **Rate Limiting**: Prevent abuse through rate limiting

### Data Protection
- **Encryption**: All data encrypted in transit and at rest
- **Access Control**: Role-based access control for operations
- **Audit Logging**: Comprehensive audit trail for all operations
- **Data Retention**: Configurable data retention policies

## 📚 Documentation Strategy

### Code Documentation
- **Docstrings**: Google-style docstrings for all functions
- **Type Hints**: Complete type annotations
- **Inline Comments**: Complex logic explained with comments
- **Architecture Docs**: High-level architecture documentation

### User Documentation
- **README**: Comprehensive setup and usage instructions
- **API Documentation**: Auto-generated API documentation
- **Configuration Guide**: Detailed configuration documentation
- **Troubleshooting**: Common issues and solutions

## 🎯 Success Criteria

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

**Note**: This planning document will be updated as the project evolves and architectural decisions are made. 