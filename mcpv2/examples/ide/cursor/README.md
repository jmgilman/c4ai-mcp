# Cursor Integration

This directory contains the configuration for integrating the Crawl4AI MCP server with Cursor.

## Setup Instructions

### 1. Enable MCP in Cursor

Cursor has built-in MCP support. No additional extensions are required.

### 2. Configure MCP Server

Add the MCP server configuration to your Cursor settings:

1. Open Cursor Settings (Cmd/Ctrl + ,)
2. Search for "MCP"
3. Add the server configuration:

```json
{
  "mcp.servers": {
    "crawl4ai-mcp": {
      "command": "uv",
      "args": ["run", "python", "examples/ide/start_server.py"],
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src"
      }
    }
  }
}
```
```

### 3. Restart Cursor

After adding the configuration, restart Cursor to ensure the MCP server is loaded.

### 4. Test Integration

Open the AI chat in Cursor and try:

```
"Please crawl the Wikipedia page about Python programming and summarize the key concepts"
```

## Configuration Details

The configuration sets up:

- **Command**: `uv run python examples/ide/start_server.py`
- **Working Directory**: Project root
- **Environment**: PYTHONPATH set to src directory
- **Server Name**: crawl4ai-mcp

## Usage Examples

### Basic Crawling
```
"Please crawl https://en.wikipedia.org/wiki/Artificial_intelligence"
```

### Research Tasks
```
"Research machine learning by crawling multiple Wikipedia pages and provide a comprehensive summary"
```

### Performance Monitoring
```
"Get the current crawl metrics and show me the success rate"
```

### Batch Operations
```
"Crawl these URLs about AI:
- https://en.wikipedia.org/wiki/Artificial_intelligence
- https://en.wikipedia.org/wiki/Machine_learning
- https://en.wikipedia.org/wiki/Deep_learning"
```

## Troubleshooting

### Server Not Starting
```bash
# Check if uv is installed
uv --version

# Test server manually
uv run python examples/ide/start_server.py
```

### AI Agent Not Responding
- Restart Cursor
- Check the MCP configuration in settings
- Verify the server is running

### Import Errors
```bash
# Ensure dependencies are installed
uv sync

# Check Python path
echo $PYTHONPATH
```

## Advanced Usage

### Custom Configuration

You can customize the server configuration by modifying the settings:

```json
{
  "mcp.servers": {
    "crawl4ai-mcp": {
      "command": "uv",
      "args": ["run", "python", "examples/ide/start_server.py"],
      "cwd": "${workspaceFolder}",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/src",
        "CRAWL4AI_MCP_LOG_LEVEL": "debug"
      }
    }
  }
}
```
```

### Multiple Servers

You can configure multiple MCP servers:

```json
{
  "mcp.servers": {
    "crawl4ai-mcp": {
      "command": "uv",
      "args": ["run", "python", "examples/ide/start_server.py"],
      "cwd": "${workspaceFolder}"
    },
    "other-mcp-server": {
      "command": "other-command",
      "args": ["arg1", "arg2"],
      "cwd": "${workspaceFolder}"
    }
  }
}
```
```