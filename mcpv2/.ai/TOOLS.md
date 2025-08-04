# Development Tools Documentation

## uv - Python Package and Project Manager

### Correct Usage Patterns

**CRITICAL**: Never use `uv pip install -e .` for project installation. Use `uv sync` instead.

#### Project Setup and Installation

```bash
# ✅ CORRECT: Install project dependencies and project itself
uv sync

# ✅ CORRECT: Install project in editable mode (equivalent to pip install -e .)
uv sync

# ❌ WRONG: Don't use uv pip install -e .
uv pip install -e .  # This is incorrect!
```

#### Key Commands

```bash
# Initialize a new project
uv init

# Sync project dependencies (installs project in editable mode by default)
uv sync

# Add a dependency
uv add <package>

# Remove a dependency
uv remove <package>

# Run a command in the project environment
uv run <command>

# Build the project
uv build

# Show dependency tree
uv tree

# Install tools globally
uv tool install <tool>

# Run tools without installation (temporary environment)
uvx <tool> [args...]
```

#### Project Configuration

The `pyproject.toml` file is the central configuration:

```toml
[project]
name = "crawl4ai-mcp"
version = "0.1.0"
description = "Modern MCP server for web crawling and RAG capabilities"
requires-python = ">=3.12"
dependencies = [
    "modelcontextprotocol[fastmcp]>=0.1.0",
    "crawl4ai>=0.1.0",
    # ... other dependencies
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "black>=23.0.0",
    # ... development dependencies
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

#### Environment Management

```bash
# uv automatically creates and manages virtual environments
# No need to manually create venv or activate it

# The project environment is created in .venv/ by default
# Can be configured with UV_PROJECT_ENVIRONMENT environment variable
export UV_PROJECT_ENVIRONMENT=./my-env  # Optional customization
```

#### Tool Management

```bash
# Install tools globally (persistent)
uv tool install ruff
uv tool install black
uv tool install mypy

# Run tools without installation (temporary)
uvx ruff --check .
uvx black .
uvx mypy src/
```

#### Dependency Groups

```bash
# Install specific dependency groups
uv sync --extra dev
uv sync --extra test

# Install all extras
uv sync --all-extras
```

### Just (justfile) Integration

The `.justfile` should use `uv run` for Python commands:

```makefile
# ✅ CORRECT: Use uv run for Python commands
test: ## Run all tests
    @echo "Running tests..."
    uv run pytest

# ✅ CORRECT: Use uv for package management
setup: ## Initialize the development environment
    @echo "Setting up development environment..."
    uv sync
    @echo "Development environment ready!"

# ❌ WRONG: Don't use uv pip install
setup-wrong:
    uv pip install -e .  # This is incorrect!
```

### Docker Integration

```dockerfile
# ✅ CORRECT: Use uv in Docker
FROM python:3.12-slim

# Install uv
RUN pip install uv

# Copy project files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen

# Copy source code
COPY src/ ./src/

# Run with uv
CMD ["uv", "run", "python", "-m", "src.main"]
```

### Migration from pip

When migrating from pip-based projects:

1. **Replace `pip install -e .`** → `uv sync`
2. **Replace `pip install -r requirements.txt`** → `uv pip sync requirements.txt`
3. **Replace `pip install package`** → `uv add package`
4. **Replace `python -m pytest`** → `uv run pytest`

### Performance Benefits

- **10-100x faster** than pip for dependency resolution
- **Automatic lockfile generation** for reproducible builds
- **Built-in virtual environment management**
- **Parallel downloads** and installations

### Best Practices

1. **Always use `uv sync`** for project installation
2. **Use `uv run`** for executing Python commands
3. **Use `uvx`** for one-off tool execution
4. **Keep `pyproject.toml`** as the single source of truth
5. **Use dependency groups** for different environments (dev, test, etc.)
6. **Let uv manage Python versions** automatically

### Common Mistakes to Avoid

```bash
# ❌ WRONG: Using pip-style commands with uv
uv pip install -e .
uv pip install package

# ❌ WRONG: Manually managing virtual environments
python -m venv .venv
source .venv/bin/activate
pip install -e .

# ❌ WRONG: Using uv pip for project installation
uv pip install -r pyproject.toml
```

### Integration with Other Tools

#### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: format
        name: Format with black
        entry: uvx black
        language: system
        types: [python]

      - id: lint
        name: Lint with ruff
        entry: uvx ruff check
        language: system
        types: [python]
```

#### CI/CD Pipelines

```yaml
# .github/workflows/test.yml
steps:
  - uses: actions/checkout@v4

  - name: Install uv
    run: |
      curl -LsSf https://astral.sh/uv/install.sh | sh

  - name: Install dependencies
    run: uv sync --frozen

  - name: Run tests
    run: uv run pytest
```

### Troubleshooting

#### Common Issues

1. **"Command not found: uv"**
   - Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`

2. **"No module named 'package'"**
   - Run `uv sync` to install project dependencies

3. **"Python version not found"**
   - Run `uv python install` to install Python versions

4. **"Lock file out of sync"**
   - Run `uv lock` to regenerate lockfile
   - Run `uv sync` to install dependencies

#### Debugging Commands

```bash
# Check uv version
uv --version

# List installed Python versions
uv python list

# Show project environment info
uv run python -c "import sys; print(sys.executable)"

# Check dependency tree
uv tree

# Show lock file status
uv lock --check
```

---

**Remember**: `uv sync` is the correct command for installing project dependencies and the project itself in editable mode. Never use `uv pip install -e .` as it's not the intended usage pattern for uv.