# MCP

MCP tools available for task assistance. **ALWAYS** use appropriate tool for current task.

## mc4ai

**PRIMARY** tool for web page crawling and RAG database indexing.

**USE** when user provides URL and you need to index content:
- `crawl_single_page` - Ingest single page
- `smart_crawl_url` - Ingest multiple pages

**ALWAYS CONFIRM** with user **BEFORE** running crawl commands.

**RAG DATABASE WORKFLOW:**
1. `get_available_sources` - Get overview of indexed content
2. `perform_rag_query` - Look up specific information

**NO CONFIRMATION** needed for RAG database queries.

## context7

**PRIMARY** tool for fetching library/package documentation.

**USE** when working with external dependencies or when user provides "library path" (ex: vercel/next.js).

**WORKFLOW:**
1. `resolve-library-id` - Resolve library path to ID
2. `get-library-docs` - Get library documentation

**STRONGLY PREFER** context7 over other sources for dependency information. Contains up-to-date, accurate documentation.

### context7 Library IDs

**USE** these specific library IDs for common libraries:

- **Textual**: `textualize/textual`
- **Just (.justfile)**: `casey/just`
- **Boto3**: `boto/boto3`
- **Pydantic**: `pydantic/pydantic`
- **ScyllaDB**: `context7/scylladb`

## git

**PRIMARY** tool for git repository operations and version control.

**USE** when working with git repositories, managing branches, commits, or repository state.

**AVAILABLE OPERATIONS:**
- Repository status and diff viewing
- Commit management and history
- Branch operations (create, checkout, list)
- File staging and repository initialization

**NO CONFIRMATION** needed for read-only operations. **CONFIRM** before destructive operations.

## github

**PRIMARY** tool for GitHub repository and platform operations.

**USE** when working with GitHub repositories, issues, pull requests, actions, or GitHub platform features.

**DYNAMIC TOOL DISCOVERY ENABLED:**
- **ONLY ONE** GitHub toolset active at a time (repos, issues, pull_requests, actions, etc.)
- **MUST** request to enable specific toolset before using its commands
- **USE** `enable_toolset` to activate needed functionality

**AVAILABLE TOOLSETS:**
- `repos` - Repository management and operations
- `issues` - Issue creation, management, and comments
- `pull_requests` - PR operations and reviews
- `actions` - GitHub Actions workflows
- `code_security` - Security scanning and alerts
- `notifications` - GitHub notifications
- `experiments` - Experimental features
- `discussions` - Repository discussions
- `context` - Repository context and metadata
- `orgs` - Organization management
- `users` - User information and search
- `secret_protection` - Secret scanning alerts
- `dependabot` - Dependabot operations
- `gists` - Gist management

**CONFIRM** before destructive operations (create, delete, modify).

## fetch

**SECONDARY** tool for fetching web content and URLs.

**PREFERENCE ORDER** for technical information:
1. **RAG database** (mc4ai) - For indexed technical content
2. **Context7** - For library/package documentation
3. **fetch** - Only when above options unavailable

**USE** fetch only when:
- RAG database lacks the specific information needed
- Context7 doesn't cover the library/tool in question
- Information not available through preferred sources

**AVAILABLE OPERATIONS:**
- Fetch web page content with optional length limits
- Extract content as markdown or raw HTML
- Handle different content types and encodings
- Retrieve specific portions of content with start indices

**PARAMETERS:**
- `url` - Target URL to fetch (required)
- `max_length` - Maximum characters to return (default: 5000)
- `start_index` - Starting character position for content
- `raw` - Return raw HTML instead of simplified content

**NO CONFIRMATION** needed for read-only fetch operations.