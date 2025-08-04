# Crawl4AI MCP Server - Development Commands
# Usage: just <command>

# Setup the development environment
setup: ## Initialize the development environment
    @echo "Setting up development environment..."
    uv sync
    uv pip install -e .
    @echo "Development environment ready!"

# Run unit tests only
test: ## Run unit tests only (no network calls)
    @echo "Running unit tests..."
    uv run pytest -m "not integration" --cov=src --cov-report=term-missing

# Run integration tests only
test-integration: ## Run integration tests (includes network calls)
    @echo "Running integration tests..."
    uv run pytest -m integration --no-cov

# Run all tests
test-all: ## Run all tests (unit + integration)
    @echo "Running all tests..."
    uv run pytest

# Run tests with coverage
test-cov: ## Run tests with coverage report (unit tests only)
    @echo "Running tests with coverage..."
    uv run pytest -m "not integration" --cov=src --cov-report=html --cov-report=term-missing

# Run specific test file
test-file file: ## Run tests for a specific file (e.g., just test-file tests/unit/test_config.py)
    @echo "Running tests for {{file}}..."
    uv run pytest {{file}}

# Format code
format: ## Format code with black and ruff
    @echo "Formatting code..."
    uv run black src tests
    uv run ruff check --fix src tests

# Lint code
lint: ## Lint code with ruff and mypy
    @echo "Linting code..."
    uv run ruff check src tests
    uv run mypy src

# Type check only
type-check: ## Run type checking with mypy
    @echo "Running type checks..."
    uv run mypy src

# Start development server
dev: ## Start the MCP server in development mode
    @echo "Starting development server..."
    uv run python -m src.main

# Build the project
build: ## Build the project package
    @echo "Building project..."
    uv build

# Clean build artifacts
clean: ## Clean build artifacts and cache
    @echo "Cleaning build artifacts..."
    rm -rf dist/
    rm -rf build/
    rm -rf .pytest_cache/
    rm -rf htmlcov/
    rm -rf .mypy_cache/
    find . -type d -name "__pycache__" -exec rm -rf {} +
    find . -name "*.pyc" -delete

# Install in development mode
install-dev: ## Install the package in development mode
    @echo "Installing in development mode..."
    uv pip install -e .

# Run security checks
security: ## Run security checks
    @echo "Running security checks..."
    uv run ruff check --select S src tests

# Run all quality checks
quality: format lint test-cov ## Run all quality checks (format, lint, test)

# Show help
default:
    @just --list

# Docker commands
docker-build: ## Build Docker image
    @echo "Building Docker image..."
    docker build -f docker/Dockerfile -t crawl4ai-mcp:latest .

docker-run: ## Run Docker container
    @echo "Running Docker container..."
    docker run -p 8051:8051 crawl4ai-mcp:latest

docker-test: ## Run tests in Docker
    @echo "Running tests in Docker..."
    docker build -f docker/Dockerfile.test -t crawl4ai-mcp-test:latest .
    docker run crawl4ai-mcp-test:latest

# Load testing
load-test: ## Run load tests
    @echo "Running load tests..."
    uv run locust -f tests/load/locustfile.py

# Generate documentation
docs: ## Generate API documentation
    @echo "Generating documentation..."
    uv run pdoc --html --output-dir docs src

# Pre-commit hooks
pre-commit: ## Run pre-commit hooks
    @echo "Running pre-commit hooks..."
    uv run pre-commit run --all-files

# Update dependencies
update-deps: ## Update project dependencies
    @echo "Updating dependencies..."
    uv lock --upgrade
    uv sync

# Show project info
info: ## Show project information
    @echo "Project: Crawl4AI MCP Server"
    @echo "Version: $(shell uv run python -c 'import toml; print(toml.load("pyproject.toml")["project"]["version"])')"
    @echo "Python: $(shell uv run python --version)"
    @echo "Dependencies:"
    @uv tree