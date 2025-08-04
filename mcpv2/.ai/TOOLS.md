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

## pytest - Testing Framework

### Testing Best Practices

**CRITICAL**: Always write comprehensive tests with proper fixtures and isolation.

#### Test Structure and Organization

```python
# ✅ CORRECT: Well-organized test structure
import pytest
from unittest.mock import patch, MagicMock

class TestMyComponent:
    """Test class for MyComponent functionality."""

    @pytest.fixture
    def sample_data(self):
        """Provide sample data for tests."""
        return {"key": "value", "number": 42}

    @pytest.fixture
    def mock_external_service(self):
        """Mock external service dependencies."""
        with patch('src.external.service') as mock:
            mock.return_value = MagicMock()
            yield mock

    def test_valid_input(self, sample_data):
        """Test with valid input data."""
        result = process_data(sample_data)
        assert result["processed"] is True
        assert result["value"] == "value"

    def test_invalid_input_raises_error(self):
        """Test that invalid input raises appropriate error."""
        with pytest.raises(ValueError, match="Invalid input"):
            process_data({})

    def test_external_service_integration(self, mock_external_service):
        """Test integration with external service."""
        result = call_external_service("test")
        mock_external_service.assert_called_once_with("test")
        assert result is not None
```

#### Fixture Best Practices

```python
# ✅ CORRECT: Proper fixture usage
import pytest
import tempfile
from pathlib import Path

@pytest.fixture(scope="function")
def temp_file():
    """Create a temporary file for testing."""
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        f.write("test content")
        temp_path = f.name

    yield Path(temp_path)

    # Cleanup
    Path(temp_path).unlink(missing_ok=True)

@pytest.fixture(scope="session")
def database_connection():
    """Create database connection for test session."""
    connection = create_test_database()
    yield connection
    connection.close()

@pytest.fixture(autouse=True)
def setup_test_environment():
    """Automatically set up test environment."""
    # Setup
    os.environ["TEST_MODE"] = "true"
    yield
    # Cleanup
    os.environ.pop("TEST_MODE", None)
```

#### Test Categories and Organization

```python
# tests/unit/test_config.py - Unit tests
# tests/integration/test_api.py - Integration tests
# tests/load/test_performance.py - Load tests
# tests/security/test_validation.py - Security tests

# ✅ CORRECT: Test file organization
"""
Unit tests for configuration system.

Tests individual components in isolation with mocked dependencies.
"""

import pytest
from unittest.mock import patch

class TestConfigValidation:
    """Test configuration validation logic."""

    def test_valid_config_accepts_good_data(self):
        """Test that valid configuration is accepted."""
        config_data = {"api_key": "valid_key", "url": "https://example.com"}
        config = Config(**config_data)
        assert config.api_key == "valid_key"

    def test_invalid_config_raises_error(self):
        """Test that invalid configuration raises appropriate error."""
        with pytest.raises(ValueError, match="API key cannot be empty"):
            Config(api_key="", url="https://example.com")
```

#### Async Testing

```python
# ✅ CORRECT: Async test patterns
import pytest
import asyncio

@pytest.mark.asyncio
async def test_async_function():
    """Test async function behavior."""
    result = await async_function()
    assert result == "expected"

@pytest.fixture
async def async_fixture():
    """Async fixture for testing."""
    connection = await create_async_connection()
    yield connection
    await connection.close()

@pytest.mark.asyncio
async def test_with_async_fixture(async_fixture):
    """Test using async fixture."""
    result = await async_fixture.query("SELECT 1")
    assert result is not None
```

#### Mocking and Patching

```python
# ✅ CORRECT: Proper mocking patterns
import pytest
from unittest.mock import patch, MagicMock, AsyncMock

class TestExternalAPICalls:
    """Test external API integration."""

    @patch('src.external.api_client.requests.get')
    def test_api_call_success(self, mock_get):
        """Test successful API call."""
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"data": "test"}

        result = call_external_api("test_url")

        mock_get.assert_called_once_with("test_url")
        assert result["data"] == "test"

    @patch('src.external.api_client.requests.get')
    def test_api_call_failure(self, mock_get):
        """Test API call failure handling."""
        mock_get.side_effect = Exception("Network error")

        with pytest.raises(ConnectionError):
            call_external_api("test_url")

    @patch('src.external.async_client.aiohttp.ClientSession.get')
    async def test_async_api_call(self, mock_get):
        """Test async API call."""
        mock_response = AsyncMock()
        mock_response.json = AsyncMock(return_value={"data": "async_test"})
        mock_get.return_value.__aenter__.return_value = mock_response

        result = await call_async_api("test_url")
        assert result["data"] == "async_test"
```

#### Parametrized Testing

```python
# ✅ CORRECT: Parametrized test patterns
import pytest

@pytest.mark.parametrize("input_data,expected", [
    ("valid_input", "processed_valid_input"),
    ("another_input", "processed_another_input"),
    ("", ValueError),
])
def test_process_input(input_data, expected):
    """Test input processing with various inputs."""
    if expected is ValueError:
        with pytest.raises(ValueError):
            process_input(input_data)
    else:
        result = process_input(input_data)
        assert result == expected

@pytest.mark.parametrize("config_data", [
    {"api_key": "key1", "url": "https://example1.com"},
    {"api_key": "key2", "url": "https://example2.com"},
])
def test_config_loading(config_data):
    """Test configuration loading with different data."""
    config = Config(**config_data)
    assert config.api_key == config_data["api_key"]
    assert config.url == config_data["url"]
```

#### Test Configuration

```python
# ✅ CORRECT: pytest configuration in pyproject.toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py", "*_test.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = [
    "--strict-markers",
    "--strict-config",
    "--cov=src",
    "--cov-report=html",
    "--cov-report=term-missing",
    "--cov-fail-under=80",
]
asyncio_mode = "auto"
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "slow: Slow running tests",
    "security: Security tests",
]
```

#### Running Tests

```bash
# ✅ CORRECT: Test execution commands
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/unit/test_config.py

# Run tests with coverage
uv run pytest --cov=src --cov-report=html

# Run only unit tests
uv run pytest -m unit

# Run tests in parallel
uv run pytest -n auto

# Run tests with verbose output
uv run pytest -v

# Run tests and stop on first failure
uv run pytest -x

# Run tests and show local variables on failure
uv run pytest -l
```

#### Test Quality Guidelines

1. **Test Isolation**: Each test should be independent and not affect others
2. **Descriptive Names**: Test names should clearly describe what they test
3. **Arrange-Act-Assert**: Structure tests with clear setup, execution, and verification
4. **Mock External Dependencies**: Don't rely on external services in unit tests
5. **Test Edge Cases**: Include tests for error conditions and boundary values
6. **Maintain Test Data**: Use fixtures to manage test data consistently
7. **Avoid Test Interdependence**: Tests should not depend on each other's execution order
8. **Use Appropriate Assertions**: Choose the right assertion for the test case
9. **Keep Tests Fast**: Unit tests should run quickly (< 1 second each)
10. **Document Complex Tests**: Add comments for complex test logic

#### Common Anti-Patterns to Avoid

```python
# ❌ WRONG: Tests that depend on each other
def test_create_user():
    user = create_user("test")
    assert user.name == "test"

def test_update_user():
    # This depends on test_create_user running first
    user = get_user("test")  # Will fail if previous test didn't run
    update_user(user, "new_name")
    assert user.name == "new_name"

# ❌ WRONG: Tests that don't clean up
def test_file_operation():
    with open("test.txt", "w") as f:
        f.write("data")
    # File is left behind, affecting other tests

# ❌ WRONG: Tests that are too broad
def test_everything():
    # This tests too many things in one test
    result = complex_function()
    assert result.field1 == "value1"
    assert result.field2 == "value2"
    assert result.field3 == "value3"
    # ... many more assertions
```

#### Integration Testing

```python
# ✅ CORRECT: Integration test patterns
import pytest
from httpx import AsyncClient

@pytest.mark.integration
class TestAPIIntegration:
    """Integration tests for API endpoints."""

    @pytest.fixture
    async def client(self):
        """Create test client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            yield client

    async def test_create_item(self, client):
        """Test item creation through API."""
        response = await client.post("/items", json={"name": "test"})
        assert response.status_code == 201
        assert response.json()["name"] == "test"

    async def test_get_item(self, client):
        """Test item retrieval through API."""
        # First create an item
        create_response = await client.post("/items", json={"name": "test"})
        item_id = create_response.json()["id"]

        # Then retrieve it
        get_response = await client.get(f"/items/{item_id}")
        assert get_response.status_code == 200
        assert get_response.json()["name"] == "test"
```

---

**Remember**: `uv sync` is the correct command for installing project dependencies and the project itself in editable mode. Never use `uv pip install -e .` as it's not the intended usage pattern for uv.