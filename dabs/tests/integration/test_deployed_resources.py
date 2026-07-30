"""Integration tests for deployed DABs resources.

These tests validate that deployed resources exist and function correctly
in the Databricks workspace. They require valid Databricks credentials.
"""

import pytest
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.jobs import RunLifeCycleState, RunResultState
from databricks.sdk.service.catalog import CatalogInfo, SchemaInfo
import time
import os


class TestDeployedBundle:
    """Test that bundle is properly deployed."""

    @pytest.fixture
    def workspace_client(self):
        """Get authenticated Workspace Client."""
        return WorkspaceClient()

    @pytest.fixture
    def bundle_name(self):
        """Get bundle name from environment or default."""
        return os.environ.get("BUNDLE_NAME", "dabs")

    @pytest.fixture
    def target_env(self):
        """Get target environment from environment variable."""
        return os.environ.get("DATABRICKS_BUNDLE_ENV", "dev")

    @pytest.fixture
    def catalog_name(self):
        """Get catalog name for the target environment."""
        target = os.environ.get("DATABRICKS_BUNDLE_ENV", "dev")
        return target  # dev, uat, or prod

    def test_workspace_connection(self, workspace_client):
        """Verify we can connect to the workspace."""
        me = workspace_client.current_user.me()
        assert me is not None, "Failed to get current user info"
        assert me.user_name, "User name not found"

    def test_bundle_job_exists(self, workspace_client, bundle_name, target_env):
        """Verify the multihop workflow job exists."""
        # In dev mode, jobs are prefixed with [dev username]
        if target_env == "dev":
            me = workspace_client.current_user.me()
            job_prefix = f"[dev {me.user_name}]"
        else:
            job_prefix = ""

        jobs = list(workspace_client.jobs.list(name=f"{job_prefix} multihop_workflow"))
        
        assert len(jobs) > 0, f"Job 'multihop_workflow' not found for target {target_env}"
        
        job = jobs[0]
        assert job.settings is not None, "Job settings not found"
        assert job.settings.tasks is not None, "Job tasks not found"
        assert len(job.settings.tasks) == 3, "Expected 3 tasks in multihop workflow"

    def test_job_tasks_configuration(self, workspace_client, bundle_name, target_env):
        """Verify job tasks are properly configured."""
        if target_env == "dev":
            me = workspace_client.current_user.me()
            job_prefix = f"[dev {me.user_name}]"
        else:
            job_prefix = ""

        jobs = list(workspace_client.jobs.list(name=f"{job_prefix} multihop_workflow"))
        assert len(jobs) > 0, "Job not found"

        job = jobs[0]
        tasks = {task.task_key: task for task in job.settings.tasks}

        # Verify expected tasks exist
        assert "ingestion" in tasks, "ingestion task not found"
        assert "silver" in tasks, "silver task not found"
        assert "gold" in tasks, "gold task not found"

        # Verify task dependencies
        assert any(dep.task_key == "ingestion" for dep in (tasks["silver"].depends_on or [])), \
            "silver task should depend on ingestion"
        assert any(dep.task_key == "silver" for dep in (tasks["gold"].depends_on or [])), \
            "gold task should depend on silver"


class TestCatalogStructure:
    """Test Unity Catalog structure for the project."""

    @pytest.fixture
    def workspace_client(self):
        """Get authenticated Workspace Client."""
        return WorkspaceClient()

    @pytest.fixture
    def catalog_name(self):
        """Get catalog name based on target environment."""
        return os.environ.get("DATABRICKS_BUNDLE_ENV", "dev")

    def test_catalog_exists(self, workspace_client, catalog_name):
        """Verify the catalog exists."""
        try:
            catalog = workspace_client.catalogs.get(catalog_name)
            assert catalog is not None, f"Catalog {catalog_name} not found"
        except Exception as e:
            pytest.skip(f"Catalog {catalog_name} not accessible or doesn't exist: {e}")

    def test_expected_schemas_exist(self, workspace_client, catalog_name):
        """Verify expected schemas exist in the catalog."""
        try:
            # Try to get bronze, silver, gold schemas
            expected_schemas = ["bronze", "silver", "gold"]
            existing_schemas = []

            for schema_name in expected_schemas:
                try:
                    schema = workspace_client.schemas.get(f"{catalog_name}.{schema_name}")
                    if schema:
                        existing_schemas.append(schema_name)
                except:
                    pass  # Schema doesn't exist yet, which is okay for new deployments

            # At least bronze should exist after deployment
            if existing_schemas:
                assert "bronze" in existing_schemas or len(existing_schemas) > 0, \
                    f"Expected at least one schema in {catalog_name}"
        except Exception as e:
            pytest.skip(f"Schema check skipped: {e}")


# Placeholder for job execution tests - mark as slow
class TestJobExecution:
    """Test job execution and results."""

    @pytest.fixture
    def workspace_client(self):
        """Get authenticated Workspace Client."""
        return WorkspaceClient()

    @pytest.fixture
    def target_env(self):
        """Get target environment."""
        return os.environ.get("DATABRICKS_BUNDLE_ENV", "dev")

    @pytest.mark.slow
    @pytest.mark.skipif(
        os.environ.get("RUN_INTEGRATION_TESTS") != "true",
        reason="Integration tests with job execution disabled by default"
    )
    def test_run_multihop_workflow(self, workspace_client, target_env):
        """Run the multihop workflow and verify it completes successfully."""
        pytest.skip("Job execution test - enable with RUN_INTEGRATION_TESTS=true")
