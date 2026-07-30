# DABs Testing Guide

This directory contains unit and integration tests for the Databricks Asset Bundle (DAB).

## Test Structure

```
tests/
├── conftest.py                 # Pytest configuration and fixtures
├── unit/                       # Unit tests (no Databricks connection needed)
│   └── test_bundle_validation.py
├── integration/                # Integration tests (requires deployed bundle)
│   └── test_deployed_resources.py
└── fixtures/                   # Test data files
```

## Running Tests

### Prerequisites

1. Install test dependencies:
```bash
pip install pytest pyyaml databricks-sdk databricks-connect
```

2. Set up Databricks authentication:
```bash
export DATABRICKS_HOST="https://dbc-d4e68981-9127.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token-here"
```

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_bundle_validation.py
```

### Run by Category

```bash
# Unit tests only (fast, no Databricks connection)
pytest tests/unit/

# Integration tests only (requires deployed bundle)
pytest tests/integration/

# Skip slow tests
pytest -m "not slow"
```

### Run in CI/CD

The GitHub Actions workflow (`.github/workflows/ci-cd.yml`) automatically runs:
- Unit tests on every push/PR
- Bundle validation
- Deployment to dev/uat/prod based on branch
- Integration tests after deployment

## Test Categories

### Unit Tests (`tests/unit/`)
- **No Databricks connection required**
- Test YAML syntax and structure
- Validate bundle configuration
- Check for required fields
- Fast execution (<1 minute)

Example:
```bash
pytest tests/unit/ -v
```

### Integration Tests (`tests/integration/`)
- **Requires deployed bundle**
- Verify resources exist in workspace
- Test job configurations
- Validate catalog structure
- Check permissions

Example:
```bash
export DATABRICKS_BUNDLE_ENV=dev
pytest tests/integration/ -v
```

### Slow Tests
Tests marked with `@pytest.mark.slow` (e.g., job execution tests) are skipped by default.

Run them explicitly:
```bash
pytest -m slow
```

Or enable all integration tests:
```bash
export RUN_INTEGRATION_TESTS=true
pytest tests/integration/
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABRICKS_HOST` | Databricks workspace URL | For integration tests |
| `DATABRICKS_TOKEN` | Authentication token | For integration tests |
| `DATABRICKS_BUNDLE_ENV` | Target environment (dev/uat/prod) | For integration tests |
| `RUN_INTEGRATION_TESTS` | Enable job execution tests | Optional |
| `RUN_DATA_QUALITY_TESTS` | Enable data quality checks | Optional |

## Writing New Tests

### Unit Test Example

```python
def test_my_unit_test():
    """Test description."""
    # Arrange
    expected = "value"
    
    # Act
    result = my_function()
    
    # Assert
    assert result == expected
```

### Integration Test Example

```python
import pytest
from databricks.sdk import WorkspaceClient

class TestMyResource:
    @pytest.fixture
    def workspace_client(self):
        return WorkspaceClient()
    
    def test_resource_exists(self, workspace_client):
        """Verify resource exists."""
        # Test implementation
        pass
```

## CI/CD Integration

### GitHub Actions Workflow

The workflow runs automatically:
1. **On PR**: Unit tests + validation
2. **On merge to develop**: Deploy to dev + integration tests
3. **On merge to main**: Deploy to uat → prod with gates

### Required Secrets

Configure in GitHub repository settings:
- `DATABRICKS_HOST`: Workspace URL
- `DATABRICKS_TOKEN`: Token for dev
- `DATABRICKS_TOKEN_UAT`: Token for UAT (optional)
- `DATABRICKS_TOKEN_PROD`: Token for production

### Manual Workflow Trigger

```bash
# Via GitHub UI: Actions tab → CI/CD Pipeline → Run workflow

# Via GitHub CLI
gh workflow run ci-cd.yml
```

## Troubleshooting

### Tests fail with "DATABRICKS_HOST not set"
**Solution**: Export environment variables:
```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token"
```

### Integration tests skip with "Job not found"
**Solution**: Deploy the bundle first:
```bash
databricks bundle deploy --target dev
```

### Tests timeout
**Solution**: Increase timeout in `pytest.ini` or skip slow tests:
```bash
pytest -m "not slow"
```

### Import errors
**Solution**: Install test dependencies:
```bash
pip install -r requirements-dev.txt
# or
pip install pytest databricks-sdk databricks-connect pyyaml
```

## Best Practices

1. **Keep unit tests fast** - No external dependencies
2. **Mark slow tests** - Use `@pytest.mark.slow`
3. **Use fixtures** - Share setup code
4. **Clear assertions** - Include helpful error messages
5. **Test isolation** - Each test should be independent
6. **Mock external calls** - In unit tests
7. **Clean up resources** - In integration tests

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Databricks SDK for Python](https://docs.databricks.com/dev-tools/sdk-python.html)
- [DABs Documentation](https://docs.databricks.com/dev-tools/bundles/)
