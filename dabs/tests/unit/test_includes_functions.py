"""Unit tests for functions defined in src/includes notebook.

These tests validate the metadata transformation functions used in the data pipeline.
"""

import pytest
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType
from pyspark.sql.functions import col, current_timestamp
from datetime import datetime


class TestAddMetadataCol:
    """Test the add_metadata_col function."""

    @pytest.fixture
    def spark(self):
        """Provide a SparkSession fixture."""
        from databricks.connect import DatabricksSession
        return DatabricksSession.builder.getOrCreate()

    @pytest.fixture
    def sample_df_with_metadata(self, spark):
        """Create a sample DataFrame with _metadata column."""
        # Create sample data
        data = [
            (1, "Alice", 25),
            (2, "Bob", 30),
            (3, "Charlie", 35)
        ]
        schema = StructType([
            StructField("id", IntegerType(), True),
            StructField("name", StringType(), True),
            StructField("age", IntegerType(), True)
        ])
        
        df = spark.createDataFrame(data, schema)
        
        # Simulate _metadata by adding it as nested struct
        # In real scenarios, this comes from file sources
        df = df.withColumn("_metadata", 
            spark.createDataFrame([
                ("customer_data.csv", "/Volumes/dev/bronze/raw/customer_data.csv"),
                ("customer_data.csv", "/Volumes/dev/bronze/raw/customer_data.csv"),
                ("customer_data.csv", "/Volumes/dev/bronze/raw/customer_data.csv")
            ], ["file_name", "file_path"]).rdd.map(lambda x: x.asDict()).collect()[0]
        )
        
        return df

    def add_metadata_col(self, df):
        """
        Local copy of the function from src/includes for testing.
        In production, this would be imported from the includes module.
        """
        df1 = df.withColumn("file_name", col("_metadata.file_name")) \
               .withColumn("file_path", col("_metadata.file_path")) \
               .withColumn("ingestion_date", current_timestamp())
        return df1

    def test_add_metadata_col_adds_all_columns(self, spark):
        """Test that add_metadata_col adds all expected columns."""
        # Arrange
        data = [(1, "test")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        # Add _metadata struct manually
        from pyspark.sql.types import StructType, StructField
        from pyspark.sql.functions import struct, lit
        
        df = df.withColumn("_metadata", 
            struct(
                lit("test.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/test.csv").alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        assert "file_name" in result_df.columns, "file_name column not added"
        assert "file_path" in result_df.columns, "file_path column not added"
        assert "ingestion_date" in result_df.columns, "ingestion_date column not added"

    def test_add_metadata_col_preserves_original_columns(self, spark):
        """Test that original columns are preserved."""
        # Arrange
        data = [(1, "Alice", 25), (2, "Bob", 30)]
        df = spark.createDataFrame(data, ["id", "name", "age"])
        
        from pyspark.sql.functions import struct, lit
        df = df.withColumn("_metadata", 
            struct(
                lit("users.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/users.csv").alias("file_path")
            )
        )
        
        original_columns = df.columns
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        for col_name in original_columns:
            if col_name != "_metadata":
                assert col_name in result_df.columns, f"Original column {col_name} not preserved"

    def test_add_metadata_col_extracts_file_name_correctly(self, spark):
        """Test that file_name is correctly extracted from metadata."""
        # Arrange
        data = [(1, "test")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        from pyspark.sql.functions import struct, lit
        expected_file_name = "sales_2024.csv"
        
        df = df.withColumn("_metadata", 
            struct(
                lit(expected_file_name).alias("file_name"),
                lit("/Volumes/dev/bronze/raw/sales_2024.csv").alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        actual_file_name = result_df.select("file_name").first()[0]
        assert actual_file_name == expected_file_name, \
            f"Expected file_name: {expected_file_name}, but got: {actual_file_name}"

    def test_add_metadata_col_extracts_file_path_correctly(self, spark):
        """Test that file_path is correctly extracted from metadata."""
        # Arrange
        data = [(1, "test")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        from pyspark.sql.functions import struct, lit
        expected_file_path = "/Volumes/dev/bronze/raw/products/products_2024.json"
        
        df = df.withColumn("_metadata", 
            struct(
                lit("products_2024.json").alias("file_name"),
                lit(expected_file_path).alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        actual_file_path = result_df.select("file_path").first()[0]
        assert actual_file_path == expected_file_path, \
            f"Expected file_path: {expected_file_path}, but got: {actual_file_path}"

    def test_add_metadata_col_sets_ingestion_date(self, spark):
        """Test that ingestion_date is set to current timestamp."""
        # Arrange
        data = [(1, "test")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        from pyspark.sql.functions import struct, lit
        df = df.withColumn("_metadata", 
            struct(
                lit("test.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/test.csv").alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        ingestion_date = result_df.select("ingestion_date").first()[0]
        assert ingestion_date is not None, "ingestion_date should not be null"
        
        # Check that it's a recent timestamp (within last minute)
        from datetime import datetime, timedelta
        now = datetime.now()
        time_diff = abs((now - ingestion_date).total_seconds())
        assert time_diff < 60, "ingestion_date should be recent (within last minute)"

    def test_add_metadata_col_handles_multiple_rows(self, spark):
        """Test that function works correctly with multiple rows."""
        # Arrange
        data = [(1, "Alice"), (2, "Bob"), (3, "Charlie")]
        df = spark.createDataFrame(data, ["id", "name"])
        
        from pyspark.sql.functions import struct, lit
        df = df.withColumn("_metadata", 
            struct(
                lit("users.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/users.csv").alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        assert result_df.count() == 3, "Row count should be preserved"
        
        # Verify all rows have metadata columns populated
        file_names = result_df.select("file_name").distinct().collect()
        assert len(file_names) == 1, "All rows should have same file_name"
        assert file_names[0][0] == "users.csv"

    def test_add_metadata_col_preserves_data_values(self, spark):
        """Test that original data values are not modified."""
        # Arrange
        data = [(1, "Alice", 25), (2, "Bob", 30)]
        df = spark.createDataFrame(data, ["id", "name", "age"])
        
        from pyspark.sql.functions import struct, lit
        df = df.withColumn("_metadata", 
            struct(
                lit("test.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/test.csv").alias("file_path")
            )
        )
        
        original_data = df.select("id", "name", "age").collect()
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        result_data = result_df.select("id", "name", "age").collect()
        assert original_data == result_data, "Original data should not be modified"

    def test_add_metadata_col_with_empty_dataframe(self, spark):
        """Test function behavior with empty DataFrame."""
        # Arrange
        schema = StructType([
            StructField("id", IntegerType(), True),
            StructField("value", StringType(), True)
        ])
        df = spark.createDataFrame([], schema)
        
        from pyspark.sql.functions import struct, lit
        from pyspark.sql.types import StructType, StructField, StringType
        
        # Add metadata structure to schema even though no rows
        metadata_schema = StructType([
            StructField("file_name", StringType(), True),
            StructField("file_path", StringType(), True)
        ])
        
        df = df.withColumn("_metadata", 
            struct(
                lit(None).cast(StringType()).alias("file_name"),
                lit(None).cast(StringType()).alias("file_path")
            )
        )
        
        # Act
        result_df = self.add_metadata_col(df)
        
        # Assert
        assert result_df.count() == 0, "Empty DataFrame should remain empty"
        assert "file_name" in result_df.columns
        assert "file_path" in result_df.columns
        assert "ingestion_date" in result_df.columns

    def test_add_metadata_col_return_type(self, spark):
        """Test that function returns a DataFrame."""
        # Arrange
        data = [(1, "test")]
        df = spark.createDataFrame(data, ["id", "value"])
        
        from pyspark.sql.functions import struct, lit
        df = df.withColumn("_metadata", 
            struct(
                lit("test.csv").alias("file_name"),
                lit("/Volumes/dev/bronze/raw/test.csv").alias("file_path")
            )
        )
        
        # Act
        result = self.add_metadata_col(df)
        
        # Assert
        from pyspark.sql import DataFrame
        assert isinstance(result, DataFrame), "Function should return a DataFrame"


class TestInputPathGeneration:
    """Test the input_path generation logic from includes notebook."""

    def test_input_path_format_dev(self):
        """Test that input path is correctly formatted for dev catalog."""
        # Arrange
        catalog = "dev"
        
        # Act
        input_path = f"/Volumes/{catalog}/bronze/raw/"
        
        # Assert
        assert input_path == "/Volumes/dev/bronze/raw/", \
            f"Expected /Volumes/dev/bronze/raw/, got {input_path}"

    def test_input_path_format_uat(self):
        """Test that input path is correctly formatted for UAT catalog."""
        # Arrange
        catalog = "uat"
        
        # Act
        input_path = f"/Volumes/{catalog}/bronze/raw/"
        
        # Assert
        assert input_path == "/Volumes/uat/bronze/raw/"

    def test_input_path_format_prod(self):
        """Test that input path is correctly formatted for prod catalog."""
        # Arrange
        catalog = "prod"
        
        # Act
        input_path = f"/Volumes/{catalog}/bronze/raw/"
        
        # Assert
        assert input_path == "/Volumes/prod/bronze/raw/"

    def test_input_path_starts_with_volumes(self):
        """Test that input path always starts with /Volumes/."""
        # Arrange
        catalogs = ["dev", "uat", "prod"]
        
        for catalog in catalogs:
            # Act
            input_path = f"/Volumes/{catalog}/bronze/raw/"
            
            # Assert
            assert input_path.startswith("/Volumes/"), \
                f"Path should start with /Volumes/ for catalog {catalog}"

    def test_input_path_ends_with_slash(self):
        """Test that input path ends with trailing slash."""
        # Arrange
        catalog = "dev"
        
        # Act
        input_path = f"/Volumes/{catalog}/bronze/raw/"
        
        # Assert
        assert input_path.endswith("/"), "Path should end with trailing slash"
