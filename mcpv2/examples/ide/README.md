# IDE Integration Examples

This directory contains example configurations for integrating the Crawl4AI MCP server with various IDEs.

## Available Examples

- **VS Code**: Complete VS Code configuration with MCP server setup
- **Cursor**: Cursor-specific configuration for AI agent integration

## Quick Start

1. Copy the configuration files to your project root
2. Install the MCP extension for your IDE
3. Restart your IDE
4. The MCP server will be automatically detected and available to AI agents

## Running the Example Script

The `start_server.py` script demonstrates how to start the MCP server programmatically:

```bash
# From the mcpv2 directory
uv run python examples/ide/start_server.py
```

**Note**: This script uses the package installed in editable mode to avoid circular import issues. The script imports from the `src` module directly, which is the correct approach for this project structure.

## Cursor IDE Configuration

For Cursor IDE integration, use the wrapper script approach:

```json
{
  "mcpServers": {
    "mcpv2": {
      "command": "/Users/josh/.containers/crawl4ai-mcp/mcpv2/start_mcp_server.sh"
    }
  }
}
```

The wrapper script ensures the server runs from the correct directory and handles all dependencies properly.

## Available MCP Tools

Once integrated, your AI agent will have access to:

- `mcp_mcpv2_health_check` - Server health monitoring
- `mcp_mcpv2_crawl_single_page` - Crawl individual web pages
- `mcp_mcpv2_crawl_multiple_pages` - Crawl multiple pages concurrently
- `mcp_mcpv2_get_crawl_metrics` - Get performance statistics
- `mcp_mcpv2_clear_crawl_data` - Clear stored data

## Testing Integration

After setup, test with your AI agent:

```
"Please crawl the Wikipedia page about Python programming"
"Get the current crawl metrics"
"Crawl multiple pages about machine learning"
```

## Troubleshooting

### Common Issues

1. **"No tools installed"**: Restart Cursor completely after configuration changes
2. **Circular import errors**: Ensure the package is installed in editable mode with `uv pip install -e .`
3. **Server not responding**: Check that the wrapper script has execute permissions

### Verification Steps

1. **Check MCP server is running**: The server should show up in Cursor's MCP panel
2. **Test health check**: Use the health check tool to verify connection
3. **Test simple crawl**: Try crawling a simple site like `https://httpbin.org/html`

## Technical Notes

- The example script uses absolute imports from the `src` module
- The package is installed in editable mode using `uv pip install -e .`
- This approach eliminates circular import issues that were present in the original implementation
- The script demonstrates proper MCP server initialization and tool registration
- The wrapper script (`start_mcp_server.sh`) ensures correct working directory and environment setup