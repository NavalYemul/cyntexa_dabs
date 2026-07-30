# Unit Tests for Includes Functions

This document describes the unit tests for functions defined in `src/includes` notebook.

## Functions Tested

### `add_metadata_col(df)`

**Purpose**: Adds metadata columns to a DataFrame for tracking file lineage and ingestion time.

**Parameters**:
- `df` (DataFrame): Input PySpark DataFrame with `_metadata` column

**Returns**: DataFrame with three additional columns:
- `file_name`: Name of the source file
- `file_path`: Full path to the source file
- `ingestion_date`: Timestamp when data was ingested

**Usage Example**:
```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()

# Read data with file metadata
df = spark.read.format("csv").option("header", "true").load("/Volumes/dev/bronze/raw/")

# Add metadata columns
df_with_metadata = add_metadata_col(df)

# Result includes: file_name, file_path, ingestion_date columns
df_with_metadata.show()
```

## Test Coverage

### Test Class: `TestAddMetadataCol`

| Test Method | Description | Assertions |
|------------|-------------|------------|
| `test_add_metadata_col_adds_all_columns` | Verifies all three metadata columns are added | Checks for file_name, file_path, ingestion_date columns |
| `test_add_metadata_col_preserves_original_columns` | Ensures original DataFrame columns remain intact | Validates all input columns exist in output |
| `test_add_metadata_col_extracts_file_name_correctly` | Tests file_name extraction from _metadata | Compares expected vs actual file_name value |
| `test_add_metadata_col_extracts_file_path_correctly` | Tests file_path extraction from _metadata | Compares expected vs actual file_path value |
| `test_add_metadata_col_sets_ingestion_date` | Validates ingestion_date is current timestamp | Checks timestamp is recent (within 1 minute) |
| `test_add_metadata_col_handles_multiple_rows` | Tests function with multiple data rows | Verifies row count preserved, metadata consistent |
| `test_add_metadata_col_preserves_data_values` | Ensures original data values unchanged | Compares input and output data values |
| `test_add_metadata_col_with_empty_dataframe` | Tests edge case of empty DataFrame | Verifies schema correct even with no rows |
| `test_add_metadata_col_return_type` | Validates return type is DataFrame | Checks isinstance(result, DataFrame) |

### Test Class: `TestInputPathGeneration`

| Test Method | Description | Assertions |
|------------|-------------|------------|
| `test_input_path_format_dev` | Tests path generation for dev catalog | Verifies "/Volumes/dev/bronze/raw/" |
| `test_input_path_format_uat` | Tests path generation for UAT catalog | Verifies "/Volumes/uat/bronze/raw/" |
| `test_input_path_format_prod` | Tests path generation for prod catalog | Verifies "/Volumes/prod/bronze/raw/" |
| `test_input_path_starts_with_volumes` | Ensures path starts with /Volumes/ | Checks string prefix |
| `test_input_path_ends_with_slash` | Ensures path has trailing slash | Checks string suffix |

## Running the Tests

### Run All Tests for Includes
```bash
pytest tests/unit/test_includes_functions.py -v
```

### Run Specific Test Class
```bash
# Test only add_metadata_col function
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol -v

# Test only input_path generation
pytest tests/unit/test_includes_functions.py::TestInputPathGeneration -v
```

### Run Specific Test Method
```bash
pytest tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_adds_all_columns -v
```

### Run with Coverage
```bash
pytest tests/unit/test_includes_functions.py --cov=src --cov-report=html
```

## Test Results Interpretation

### Successful Test Output
```
tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_adds_all_columns PASSED
tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_preserves_original_columns PASSED
...
================================ 14 passed in 5.23s =================================
```

### Failed Test Example
```
FAILED tests/unit/test_includes_functions.py::TestAddMetadataCol::test_add_metadata_col_extracts_file_name_correctly
AssertionError: Expected file_name: sales_2024.csv, but got: None
```

## CI/CD Integration

These tests run automatically in the CI/CD pipeline:

1. **On every commit**: Unit tests run via pre-commit hook
2. **On PR**: Full test suite runs in GitHub Actions
3. **Before deployment**: Tests must pass before bundle deployment

### GitHub Actions Workflow
```yaml
- name: Run unit tests
  run: pytest tests/unit/ -v --tb=short
```

### Makefile Target
```bash
make test-unit
```

## Troubleshooting

### Common Issues

#### Issue: "databricks.connect module not found"
**Solution**: Install test dependencies
```bash
pip install -r requirements-dev.txt
```

#### Issue: "SparkSession not available"
**Solution**: Set DATABRICKS_HOST and DATABRICKS_TOKEN
```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="your-token"
```

#### Issue: Tests timeout
**Solution**: The default timeout is 300 seconds. Increase in pytest.ini if needed.

## Best Practices

1. **Keep tests isolated**: Each test should be independent
2. **Use descriptive names**: Test method names should explain what they test
3. **Test edge cases**: Include empty DataFrames, nulls, special characters
4. **Mock external dependencies**: Don't rely on actual files or tables in unit tests
5. **Fast execution**: Unit tests should run in seconds, not minutes

## Adding New Tests

When adding new functions to `src/includes`, follow this pattern:

```python
class TestYourNewFunction:
    """Test the your_new_function."""
    
    @pytest.fixture
    def spark(self):
        """Provide SparkSession."""
        from databricks.connect import DatabricksSession
        return DatabricksSession.builder.getOrCreate()
    
    def test_your_new_function_basic_behavior(self, spark):
        """Test basic functionality."""
        # Arrange
        input_data = ...
        
        # Act
        result = your_new_function(input_data)
        
        # Assert
        assert result == expected_output
```

## References

- [pytest Documentation](https://docs.pytest.org/)
- [PySpark Testing Guide](https://spark.apache.org/docs/latest/api/python/user_guide/testing.html)
- [Databricks Connect](https://docs.databricks.com/dev-tools/databricks-connect.html)
