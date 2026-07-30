"""Unit tests for DABs bundle configuration validation.

These tests validate the bundle structure, YAML syntax, and configuration
without deploying to Databricks. They can run in CI/CD pipelines without
requiring Databricks credentials.
"""

import pytest
import yaml
import os
from pathlib import Path
import json
import subprocess


class TestBundleStructure:
    """Test the basic structure and presence of required files."""

    @pytest.fixture
    def bundle_root(self):
        """Get the bundle root directory."""
        return Path(__file__).parent.parent.parent

    def test_databricks_yml_exists(self, bundle_root):
        """Verify databricks.yml exists in the bundle root."""
        databricks_yml = bundle_root / "databricks.yml"
        assert databricks_yml.exists(), "databricks.yml not found in bundle root"

    def test_resources_directory_exists(self, bundle_root):
        """Verify resources directory exists."""
        resources_dir = bundle_root / "resources"
        assert resources_dir.exists(), "resources directory not found"
        assert resources_dir.is_dir(), "resources should be a directory"

    def test_tests_directory_exists(self, bundle_root):
        """Verify tests directory exists."""
        tests_dir = bundle_root / "tests"
        assert tests_dir.exists(), "tests directory not found"


class TestBundleConfiguration:
    """Test the bundle configuration in databricks.yml."""

    @pytest.fixture
    def bundle_config(self):
        """Load and parse databricks.yml."""
        bundle_root = Path(__file__).parent.parent.parent
        with open(bundle_root / "databricks.yml") as f:
            return yaml.safe_load(f)

    def test_bundle_name_defined(self, bundle_config):
        """Verify bundle name is defined."""
        assert "bundle" in bundle_config, "bundle section not found"
        assert "name" in bundle_config["bundle"], "bundle.name not defined"
        assert bundle_config["bundle"]["name"], "bundle.name is empty"

    def test_bundle_uuid_defined(self, bundle_config):
        """Verify bundle UUID is defined."""
        assert "uuid" in bundle_config["bundle"], "bundle.uuid not defined"
        uuid = bundle_config["bundle"]["uuid"]
        assert uuid, "bundle.uuid is empty"
        # Basic UUID format check
        assert len(uuid.split("-")) == 5, "UUID format appears invalid"

    def test_targets_defined(self, bundle_config):
        """Verify at least one target is defined."""
        assert "targets" in bundle_config, "targets section not found"
        assert len(bundle_config["targets"]) > 0, "No targets defined"

    def test_dev_target_exists(self, bundle_config):
        """Verify dev target exists and is properly configured."""
        assert "dev" in bundle_config["targets"], "dev target not found"
        dev_target = bundle_config["targets"]["dev"]
        assert "mode" in dev_target, "dev target mode not defined"
        assert dev_target["mode"] == "development", "dev target should use development mode"

    def test_default_target_defined(self, bundle_config):
        """Verify a default target is defined."""
        targets = bundle_config["targets"]
        default_found = False
        for target_name, target_config in targets.items():
            if target_config.get("default") is True:
                default_found = True
                break
        assert default_found, "No default target defined"

    def test_catalog_variable_defined(self, bundle_config):
        """Verify catalog variable is defined."""
        assert "variables" in bundle_config, "variables section not found"
        assert "catalog" in bundle_config["variables"], "catalog variable not defined"

    def test_production_targets_have_root_path(self, bundle_config):
        """Verify production mode targets have explicit root_path."""
        targets = bundle_config["targets"]
        for target_name, target_config in targets.items():
            if target_config.get("mode") == "production":
                assert "workspace" in target_config, f"{target_name}: production target missing workspace config"
                assert "root_path" in target_config["workspace"], f"{target_name}: production target missing root_path"


class TestResourceFiles:
    """Test individual resource YAML files."""

    @pytest.fixture
    def resource_files(self):
        """Get all resource YAML files."""
        bundle_root = Path(__file__).parent.parent.parent
        resources_dir = bundle_root / "resources"
        return list(resources_dir.glob("*.yml")) + list(resources_dir.glob("*.yaml"))

    def test_resource_files_exist(self, resource_files):
        """Verify at least one resource file exists."""
        assert len(resource_files) > 0, "No resource files found in resources/"

    def test_resource_files_valid_yaml(self, resource_files):
        """Verify all resource files are valid YAML."""
        for resource_file in resource_files:
            with open(resource_file) as f:
                try:
                    yaml.safe_load(f)
                except yaml.YAMLError as e:
                    pytest.fail(f"Invalid YAML in {resource_file.name}: {e}")

    def test_resource_files_have_resources_key(self, resource_files):
        """Verify all resource files have a 'resources' top-level key."""
        for resource_file in resource_files:
            with open(resource_file) as f:
                content = yaml.safe_load(f)
                assert "resources" in content, f"{resource_file.name}: missing 'resources' key"

    def test_job_resources_have_required_fields(self, resource_files):
        """Verify job resources have required fields."""
        for resource_file in resource_files:
            if ".job." in resource_file.name:
                with open(resource_file) as f:
                    content = yaml.safe_load(f)
                    if "jobs" in content.get("resources", {}):
                        for job_name, job_config in content["resources"]["jobs"].items():
                            assert "name" in job_config, f"{resource_file.name}: job {job_name} missing 'name'"
                            assert "tasks" in job_config, f"{resource_file.name}: job {job_name} missing 'tasks'"
                            assert len(job_config["tasks"]) > 0, f"{resource_file.name}: job {job_name} has no tasks"


class TestBundleValidation:
    """Test bundle validation using Databricks CLI."""

    @pytest.fixture
    def bundle_root(self):
        """Get the bundle root directory."""
        return Path(__file__).parent.parent.parent

    def test_bundle_validate_syntax(self, bundle_root):
        """Test bundle validation with --strict flag."""
        # Skip if DATABRICKS_HOST is not set (not in CI environment)
        if not os.environ.get("DATABRICKS_HOST"):
            pytest.skip("Skipping CLI validation - DATABRICKS_HOST not set")

        result = subprocess.run(
            ["databricks", "bundle", "validate", "--strict", "--target", "dev"],
            cwd=bundle_root,
            capture_output=True,
            text=True
        )

        assert result.returncode == 0, (
            f"Bundle validation failed:\n"
            f"STDOUT: {result.stdout}\n"
            f"STDERR: {result.stderr}"
        )

    def test_bundle_schema(self, bundle_root):
        """Test that bundle generates valid JSON schema."""
        # Skip if DATABRICKS_HOST is not set
        if not os.environ.get("DATABRICKS_HOST"):
            pytest.skip("Skipping schema test - DATABRICKS_HOST not set")

        result = subprocess.run(
            ["databricks", "bundle", "schema"],
            cwd=bundle_root,
            capture_output=True,
            text=True
        )

        assert result.returncode == 0, f"Bundle schema generation failed: {result.stderr}"
        
        # Verify output is valid JSON
        try:
            json.loads(result.stdout)
        except json.JSONDecodeError as e:
            pytest.fail(f"Bundle schema output is not valid JSON: {e}")
