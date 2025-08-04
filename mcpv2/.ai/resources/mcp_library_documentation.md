# MCP Library Documentation

## Overview

This document contains all findings and important information about the Model Context Protocol (MCP) Python SDK that we're using in this project. **This document is MANDATORY reading for any work involving MCP functionality.**

## Critical Information

### Package Name
- **Correct Package**: `mcp[cli]` (NOT `modelcontextprotocol`)
- **Installation**: `uv add "mcp[cli]>=1.12.3"`
- **Repository**: https://github.com/modelcontextprotocol/python-sdk

### If You Get Stuck
If you encounter issues or need more information about the MCP library:
1. **Fetch the repository page**: Use the fetch MCP tool to load https://github.com/modelcontextprotocol/python-sdk
2. **Use Context7**: Use the Context7 MCP to get detailed documentation and code examples
3. **Command**: `mcp_context7_get-library-docs` with library ID `/modelcontextprotocol/python-sdk`

## Key Findings

### 1. FastMCP Framework
The primary way to create MCP servers is using the `FastMCP` class:

```python
from mcp.server.fastmcp import FastMCP

# Create server
mcp = FastMCP("server-name")

# Register tools using decorators
@mcp.tool()
def my_tool(param: str) -> str:
    """Tool description"""
    return "result"

# Run server
mcp.run()
```

### 2. Tool Registration
Tools are registered using decorators, not manual registration:

```python
# ✅ CORRECT - Use decorators
@mcp.tool()
def health_check() -> str:
    """Check server health"""
    return "healthy"

# ❌ WRONG - Don't manually register tools
# This approach doesn't work with FastMCP
```

### 3. Server Initialization
- **Constructor**: `FastMCP("name")` (no version parameter)
- **Running**: `mcp.run()` (not async)
- **Transport**: Defaults to stdio, can be configured

### 4. Configuration Integration
The server integrates with our existing configuration system:

```python
class Crawl4AIMCPServer:
    def __init__(self, config: Config):
        self.config = config
        self.server = FastMCP("crawl4ai-mcp")
        self._register_tools()
```

### 5. Logging
- Use structured logging with `structlog`
- Configurable log levels
- JSON formatting for production

## Common Patterns

### Tool Definition
```python
@mcp.tool()
def crawl_single_page(url: str) -> str:
    """Crawl a single web page"""
    # Implementation here
    return "crawled content"
```

### Resource Definition
```python
@mcp.resource("file://documents/{name}")
def read_document(name: str) -> str:
    """Read a document by name"""
    return f"Content of {name}"
```

### Prompt Definition
```python
@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """Generate a greeting prompt"""
    return f"Hello {name}!"
```

## Error Handling

### Common Issues
1. **Wrong package name**: Use `mcp[cli]`, not `modelcontextprotocol`
2. **Manual tool registration**: Use decorators instead
3. **Version parameter**: FastMCP doesn't accept version in constructor
4. **Async run**: FastMCP.run() is not async

### Debugging
- Check package installation: `uv list | grep mcp`
- Verify imports: `from mcp.server.fastmcp import FastMCP`
- Test basic server creation before adding tools

## Testing Strategy

### Unit Tests
- Mock FastMCP to avoid actual server startup
- Test tool registration using decorators
- Verify configuration integration

### Integration Tests
- Test server creation and initialization
- Verify tool registration patterns
- Test configuration loading

## Dependencies

### Required Packages
```toml
dependencies = [
    "mcp[cli]>=1.12.3",
    # ... other dependencies
]
```

### Development Dependencies
```toml
[project.optional-dependencies]
dev = [
    "pytest>=8.4.1",
    "pytest-asyncio>=1.1.0",
    "pytest-cov>=6.2.1",
    # ... other dev dependencies
]
```

## Architecture Notes

### Server Structure
```
src/mcp/
├── server.py          # Main server implementation
├── tools.py           # Tool implementations (future)
└── resources.py       # Resource implementations (future)
```

### Configuration Integration
- Server uses `Config` from `src.config`
- Logging level from `config.server.log_level`
- All configuration validated by Pydantic

## Future Development

### Next Steps
1. Implement actual crawling tools
2. Add resource endpoints for crawled data
3. Integrate with Supabase for storage
4. Add OpenRouter integration for embeddings

### Tool Categories to Implement
- **Crawling Tools**: `crawl_single_page`, `smart_crawl_url`
- **RAG Tools**: `perform_rag_query`, `search_code_examples`
- **Management Tools**: `get_available_sources`, `check_ai_script_hallucinations`

## References

### Official Documentation
- **GitHub Repository**: https://github.com/modelcontextprotocol/python-sdk
- **Context7 Library ID**: `/modelcontextprotocol/python-sdk`
- **Documentation**: Available via Context7 MCP tool

### Code Examples
- **Quickstart**: See GitHub README for basic examples
- **Advanced Usage**: Use Context7 for detailed examples
- **Testing**: See our test files for patterns

## Important Reminders

1. **Always use `mcp[cli]` package name**
2. **Use decorators for tool registration**
3. **FastMCP constructor takes only name parameter**
4. **Use `mcp.run()` to start server**
5. **Integrate with existing configuration system**
6. **Use structured logging for production**

## Troubleshooting

### Package Issues
```bash
# Check installed packages
uv list | grep mcp

# Reinstall if needed
uv remove mcp
uv add "mcp[cli]>=1.12.3"
```

### Import Issues
```python
# ✅ Correct imports
from mcp.server.fastmcp import FastMCP
from mcp.types import Tool, CallToolRequest

# ❌ Wrong imports (don't use these)
from modelcontextprotocol import ...
```

### Testing Issues
- Mock FastMCP to avoid actual server startup
- Use proper configuration mocks
- Test decorator-based tool registration

---

**Remember**: If you encounter any issues or need more detailed information, use the fetch MCP tool to load the GitHub repository and Context7 to get comprehensive documentation and code examples.