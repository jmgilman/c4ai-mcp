# VS Code Integration

This directory contains the configuration for integrating the Crawl4AI MCP server with VS Code.

## Setup Instructions

### 1. Install MCP Extension

Install the MCP extension for VS Code:
- Open VS Code
- Go to Extensions (Ctrl+Shift+X)
- Search for "MCP" and install the official extension

### 2. Copy Configuration

Copy the `.vscode` directory to your project root:

```bash
cp -r examples/ide/vscode/.vscode ./
```

### 3. Verify Installation

1. Open your project in VS Code
2. Open the Command Palette (Ctrl+Shift+P)
3. Type "MCP: List Servers"
4. You should see "crawl4ai-mcp" listed

### 4. Test with AI Agent

In VS Code's AI chat or command palette, try:

```
"Please crawl the Wikipedia page about Python programming"
"Get the current crawl metrics"
"Crawl multiple pages about machine learning"
```

## Configuration Details

The configuration sets up:

- **Command**: `uv run python examples/ide/start_server.py`
- **Working Directory**: Project root
- **Environment**: PYTHONPATH set to src directory
- **Server Name**: crawl4ai-mcp

## Troubleshooting

### Server Not Starting
```bash
# Check if uv is installed
uv --version

# Test server manually
uv run python examples/ide/start_server.py
```

### Tools Not Appearing
- Restart VS Code
- Check the MCP extension is installed
- Verify the configuration in `.vscode/settings.json`

### Import Errors
```bash
# Ensure dependencies are installed
uv sync

# Check Python path
echo $PYTHONPATH
```