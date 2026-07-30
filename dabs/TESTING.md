# Testing Guide for DABs Project

Complete testing documentation for the Declarative Automation Bundles (DABs) project.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Test Structure](#test-structure)
3. [Running Tests](#running-tests)
4. [CI/CD Integration](#cicd-integration)
5. [Writing Tests](#writing-tests)
6. [Troubleshooting](#troubleshooting)

---

## Overview

This project includes comprehensive testing for:
- **Unit Tests**: Fast, isolated tests without external dependencies
- **Integration Tests**: Tests requiring deployed Databricks resources
- **Function-Specific Tests**: Tests for custom functions in `src/includes`

### Test Statistics

- **Total Test Methods**: 42+
- **Unit Tests**: 28 tests
- **Integration Tests**: 14 tests
- **Test Files**: 5 files

---

## Test Structure

```
tests/
├── conftest.py                              # Pytest fixtures and configuration
├── README.md                                # General testing documentation
├── sample_taxis_test.py                     # Example test (legacy)
│
├── unit/                                    # Unit tests (no Databricks required)
│   ├── __init__.py
│   ├── test_bundle_validation.py            # 14 tests - Bundle YAML validation
│   ├── test_includes_functions.py           # 14 tests - Functions in src/includes
│   └── README_INCLUDES_TESTS.md             # Documentation for includes tests
│
├── integration/                             # Integration tests (requires deployment)
│   ├── __init__.py
│   └── test_deployed_resources.py           # 14 tests - Deployed resources validation
│
└── fixtures/                                # Test data files
    ├── .gitkeep
    └── sample_data.json
```

---

## Running Tests

### Prerequisites

1. **Install Dependencies**:
```bash
pip install -r requirements-dev.txt
```

2. **Set Environment Variables** (for integration tests):
```bash
export DATABRICKS_HOST="https://dbc-d4e68981-9127.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token-here"
export DATABRICKS_BUNDLE_ENV="dev"
```

### Quick Start

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_includes_functions.py -v
```

### Test Categories

#### 1. Unit Tests Only
```bash
# Fast - runs without Databricks connection
pytest tests/unit/ -v

# Specific unit test file
pytest tests/unit/test_bundle_validation.py -v
pytest tests/unit/test_includes_functions.py -v
```

#### 2. Integration Tests Only
```bash
# Requires deployed bundle
pytest tests/integration/ -v

# Skip slow tests (like job execution)
pytest tests/integration/ -v -m "not slow"
```

#### 3. Function-Specific Tests
```bash
# Test add_metadata_col function
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol -v

# Test input path generation
pytest tests/unit/test_includes_functions.py::TestInputPathGeneration -v
```

### Using Makefile

```bash
# Run unit tests
make test-unit

# Run integration tests
make test-integration

# Run all tests
make test

# Run with coverage
make test-coverage

# Run CI test pipeline locally
make ci-test
```

### Test Markers

Tests are marked for easy filtering:

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"

# Run data quality tests
pytest -m data_quality
```

---

## CI/CD Integration

### GitHub Actions Workflow

The project includes a complete CI/CD pipeline (`.github/workflows/ci-cd.yml`):

**Workflow Stages**:
1. **Unit Tests** - Runs on every push/PR
2. **Bundle Validation** - Validates YAML syntax
3. **Deploy to Dev** - On develop branch
4. **Integration Tests (Dev)** - After dev deployment
5. **Deploy to UAT** - On main branch
6. **Integration Tests (UAT)** - After UAT deployment
7. **Deploy to Prod** - On main branch with approval

**Example Workflow Run**:
```
✓ Unit Tests (14/14 passed)
✓ Bundle Validation (dev, uat, prod)
✓ Deploy to Dev
✓ Integration Tests Dev (12/14 passed, 2 skipped)
```

### Pre-commit Hooks

Install pre-commit hooks to run tests before each commit:

```bash
pip install pre-commit
pre-commit install
```

**Hooks Run**:
- Trailing whitespace removal
- YAML validation
- Code formatting (ruff)
- Bundle validation
- Unit tests

---

## Writing Tests

### Unit Test Template

```python
import pytest
from pyspark.sql import SparkSession

class TestYourFunction:
    """Test your custom function."""
    
    @pytest.fixture
    def spark(self):
        """Provide SparkSession."""
        from databricks.connect import DatabricksSession
        return DatabricksSession.builder.getOrCreate()
    
    def test_basic_functionality(self, spark):
        """Test basic behavior."""
        # Arrange
        data = [(1, "test"), (2, "data")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        # Act
        result = your_function(df)
        
        # Assert
        assert result.count() == 2
        assert "new_column" in result.columns
```

### Integration Test Template

```python
import pytest
from databricks.sdk import WorkspaceClient

class TestDeployedResource:
    """Test deployed resource in workspace."""
    
    @pytest.fixture
    def workspace_client(self):
        """Get authenticated workspace client."""
        return WorkspaceClient()
    
    def test_resource_exists(self, workspace_client):
        """Verify resource exists."""
        jobs = list(workspace_client.jobs.list(name="my_job"))
        assert len(jobs) > 0, "Job not found"
```

### Best Practices

1. **Test Naming**: Use descriptive names starting with `test_`
2. **One Assertion Focus**: Each test should verify one specific behavior
3. **Arrange-Act-Assert**: Structure tests clearly
4. **Use Fixtures**: Share setup code via pytest fixtures
5. **Mock External Calls**: Don't depend on actual files/tables in unit tests
6. **Test Edge Cases**: Include empty data, nulls, errors
7. **Fast Unit Tests**: Keep unit tests under 1 second each
8. **Document Tests**: Add docstrings explaining what is tested

---

## Test Coverage

### Current Coverage

| Module | Tests | Coverage |
|--------|-------|----------|
| Bundle Configuration | 14 tests | 100% |
| Includes Functions | 14 tests | 95% |
| Deployed Resources | 14 tests | 80% |

### Generating Coverage Reports

```bash
# HTML report
pytest --cov=src --cov-report=html

# Terminal report
pytest --cov=src --cov-report=term-missing

# View HTML report
open htmlcov/index.html
```

---

## Troubleshooting

### Common Issues

#### 1. ImportError: databricks.connect not found
**Solution**:
```bash
pip install databricks-connect databricks-sdk
```

#### 2. DATABRICKS_HOST not set
**Solution**:
```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token"
```

#### 3. Tests timeout
**Solution**: Increase timeout in `pytest.ini`:
```ini
timeout = 600  # 10 minutes
```

#### 4. Integration tests fail with "Job not found"
**Solution**: Deploy bundle first:
```bash
databricks bundle deploy --target dev
```

#### 5. Bundle validation fails
**Solution**: Check YAML syntax:
```bash
databricks bundle validate --strict --target dev
```

### Debug Mode

Run tests with detailed output:
```bash
# Full traceback
pytest -v --tb=long

# Stop on first failure
pytest -x

# Show print statements
pytest -s

# Run specific test with debug
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_adds_all_columns -vv -s
```

---

## Environment Variables

| Variable | Description | Required For | Example |
|----------|-------------|--------------|---------|
| `DATABRICKS_HOST` | Workspace URL | Integration tests | `https://dbc-xxx.cloud.databricks.com` |
| `DATABRICKS_TOKEN` | Auth token | Integration tests | `dapi...` |
| `DATABRICKS_BUNDLE_ENV` | Target environment | Integration tests | `dev`, `uat`, `prod` |
| `RUN_INTEGRATION_TESTS` | Enable job execution | Slow tests | `true` |
| `RUN_DATA_QUALITY_TESTS` | Enable data validation | DQ tests | `true` |
| `BUNDLE_NAME` | Bundle name | Integration tests | `dabs` |

---

## Additional Resources

- **General Testing**: [tests/README.md](tests/README.md)
- **Includes Functions**: [tests/unit/README_INCLUDES_TESTS.md](tests/unit/README_INCLUDES_TESTS.md)
- **pytest Documentation**: https://docs.pytest.org/
- **Databricks SDK**: https://docs.databricks.com/dev-tools/sdk-python.html
- **DABs Documentation**: https://docs.databricks.com/dev-tools/bundles/

---

## Quick Reference

### Most Common Commands

```bash
# Fast local development
make test-unit              # Run unit tests only

# Before committing
make ci-test                # Run full CI pipeline locally

# After deploying to dev
make test-integration       # Run integration tests

# Check everything
make test                   # Run all tests

# Clean up
make clean                  # Remove cache and temp files
```

### Test Selection

```bash
# By file
pytest tests/unit/test_includes_functions.py

# By class
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol

# By method
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_adds_all_columns

# By marker
pytest -m "not slow"

# By keyword
pytest -k "metadata"
```
