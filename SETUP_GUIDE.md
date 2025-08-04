# Crawl4AI MCP Server Setup Guide

This guide will help you set up the Crawl4AI MCP server with OpenRouter support. This fork adds OpenRouter integration for better model flexibility and cost optimization.

## 🚀 Quick Start

1. **Get API Keys** (5 minutes)
2. **Set up Supabase** (10 minutes)
3. **Configure environment** (2 minutes)
4. **Start the server** (1 minute)

## 📋 Prerequisites

- **Docker** installed and running
- **API Keys**: OpenAI and OpenRouter
- **Supabase account** (free tier works fine)

## 🔑 Step 1: Get Your API Keys

### OpenAI API Key (for embeddings)
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key (starts with `sk-`)

### OpenRouter API Key (for LLM completions)
1. Go to [OpenRouter](https://openrouter.ai/keys)
2. Sign up/login and create an API key
3. Copy the key (starts with `sk-or-`)

**Why OpenRouter?** It gives you access to 200+ models from multiple providers (OpenAI, Anthropic, Google, Meta, etc.) with automatic failover and cost optimization.

## 🗄️ Step 2: Set Up Supabase Database

### Create Supabase Project
1. Go to [Supabase](https://supabase.com/)
2. Create a new project
3. Wait for setup to complete

### Set Up Database Schema
1. In your Supabase dashboard, go to **SQL Editor**
2. Create a new query
3. Copy and paste the contents of `crawled_pages.sql` from this project
4. Run the query to create the necessary tables and functions

### Get Your Supabase Credentials
1. Go to **Settings** → **API** in your Supabase dashboard
2. Copy your **Project URL** (looks like `https://your-project-id.supabase.co`)
3. Copy your **service_role key** (not the anon key - it's longer and starts with `eyJ`)

## ⚙️ Step 3: Configure Environment

### Create Configuration File
```bash
# Copy the template
cp env.template .env

# Edit the file with your actual values
nano .env  # or use your preferred editor
```

### Fill in Your Values
Replace the placeholder values in `.env`:

```bash
# API Keys (REQUIRED)
OPENAI_API_KEY=sk-your-openai-key-here
OPENROUTER_API_KEY=sk-or-your-openrouter-key-here

# Supabase (REQUIRED)
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_SERVICE_KEY=eyJ-your-service-key-here

# LLM Model (choose one)
MODEL_CHOICE=openai/gpt-4.1-nano  # Fast and cheap
# MODEL_CHOICE=anthropic/claude-3-haiku  # Good quality
# MODEL_CHOICE=google/gemini-flash-1.5  # Very fast
```

### Recommended Configuration for Beginners
```bash
# Start with these settings
USE_HYBRID_SEARCH=true
USE_RERANKING=true
USE_CONTEXTUAL_EMBEDDINGS=false
USE_AGENTIC_RAG=false
USE_KNOWLEDGE_GRAPH=false
```

## 🚀 Step 4: Start the Server

### Option A: Docker Compose (Recommended - includes Neo4j)
```bash
# Start both MCP server and Neo4j
just compose-up

# Check status
just compose-status

# View logs
just compose-logs

# Stop everything
just compose-down
```

### Option B: Individual Docker Containers
```bash
# Start the server
just start

# Or use the direct script
./startup.sh
```

### Verify It's Working
```bash
# Check if container is running
just status

# View logs
just logs
```

You should see output indicating the server is running on port 8051.

## 🧪 Step 5: Test the Setup

### Test Basic Functionality
The server provides these main tools:

1. **`crawl_single_page`** - Crawl a single webpage
2. **`smart_crawl_url`** - Intelligently crawl websites, sitemaps, or text files
3. **`get_available_sources`** - List crawled sources
4. **`perform_rag_query`** - Search crawled content

### Example: Crawl a Documentation Site
You can test by crawling a documentation site:

```bash
# The server will be available at http://localhost:8051
# You can connect to it from your MCP client
```

## 🔧 Available Tools

### Core Tools (Always Available)
- **`crawl_single_page`**: Quick single page crawl
- **`smart_crawl_url`**: Intelligent crawling based on URL type
- **`get_available_sources`**: List available data sources
- **`perform_rag_query`**: Search crawled content

### Optional Tools (Based on Configuration)
- **`search_code_examples`**: Find code examples (requires `USE_AGENTIC_RAG=true`)
- **`parse_github_repository`**: Parse repos into knowledge graph (requires `USE_KNOWLEDGE_GRAPH=true`)
- **`check_ai_script_hallucinations`**: Validate AI-generated code (requires `USE_KNOWLEDGE_GRAPH=true`)
- **`query_knowledge_graph`**: Explore knowledge graph (requires `USE_KNOWLEDGE_GRAPH=true`)

### Knowledge Graph Features (with docker-compose)
When using `docker-compose`, you get access to advanced AI hallucination detection:
- **Parse GitHub repositories** into Neo4j knowledge graphs
- **Validate AI-generated code** against real repository structures
- **Detect hallucinations** in method calls, imports, and class usage
- **Explore codebases** through the knowledge graph

## 🎯 Integration with MCP Clients

### For Claude Desktop
Add to your MCP configuration:
```json
{
  "mcpServers": {
    "crawl4ai-rag": {
      "transport": "sse",
      "url": "http://localhost:8051/sse"
    }
  }
}
```

### For Claude Code
```bash
claude mcp add-json crawl4ai-rag '{"type":"sse","url":"http://localhost:8051/sse"}' --scope user
```

## 💡 Usage Examples

### Crawl Documentation
```
"Please crawl the FastAPI documentation and then search for information about dependency injection"
```

### Search Crawled Content
```
"Search the crawled content for information about authentication methods"
```

### Get Available Sources
```
"What documentation sources have been crawled so far?"
```

## 🔍 Troubleshooting

### Common Issues

**"Container failed to start"**
- Check if port 8051 is available
- Verify Docker is running
- Check the logs: `just logs`

**"API key errors"**
- Verify your OpenAI and OpenRouter API keys are correct
- Check your Supabase credentials
- Ensure all required environment variables are set

**"Database errors"**
- Make sure you ran the `crawled_pages.sql` script in Supabase
- Verify your Supabase service key (not anon key)
- Check your Supabase project URL

### Useful Commands
```bash
# View container status
just status

# View recent logs
just logs-recent

# Restart the server
just restart

# Stop the server
just stop

# Clean up everything
just clean
```

## 🎛️ Advanced Configuration

### RAG Strategy Options
- **`USE_CONTEXTUAL_EMBEDDINGS`**: Enhanced embeddings (slower, more accurate)
- **`USE_HYBRID_SEARCH`**: Combine keyword + semantic search (recommended)
- **`USE_AGENTIC_RAG`**: Extract code examples (useful for coding)
- **`USE_RERANKING`**: Improve result relevance (recommended)
- **`USE_KNOWLEDGE_GRAPH`**: AI hallucination detection (advanced)

### Model Choices
Popular OpenRouter models:
- `openai/gpt-4.1-nano` - Fast, cheap
- `openai/gpt-4.1-mini` - Good balance
- `anthropic/claude-3-haiku` - Fast, good quality
- `google/gemini-flash-1.5` - Very fast
- `meta-llama/llama-3.1-8b-instruct` - Local-like

## 🆘 Need Help?

1. Check the logs: `just logs`
2. Verify your configuration: `cat .env`
3. Test API keys manually
4. Check Supabase dashboard for database issues

The server should be ready to use once you see it running on port 8051!