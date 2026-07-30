# Catalog Isolation Strategy

This project uses **catalog-level isolation** for managing multiple environments (dev, uat, prod) within a single Databricks workspace.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│         Single Databricks Workspace                         │
│  https://dbc-d4e68981-9127.cloud.databricks.com            │
└─────────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
     ┌──────▼─────┐  ┌─────▼──────┐ ┌─────▼──────┐
     │ dev catalog│  │ uat catalog│ │ prod catalog│
     └────────────┘  └────────────┘ └─────────────┘
```

## Key Principles

### ✅ What This Approach Uses

* **Single Workspace**: All environments share one workspace
* **Single Authentication**: One `DATABRICKS_TOKEN` for all deployments
* **Catalog Isolation**: Separate catalogs (dev, uat, prod) for environment separation
* **Same Host**: `https://dbc-d4e68981-9127.cloud.databricks.com` for all targets

### ❌ What This Approach Does NOT Use

* ❌ Multiple workspaces (workspace-level isolation)
* ❌ Multiple authentication tokens (DATABRICKS_TOKEN_UAT, DATABRICKS_TOKEN_PROD)
* ❌ Separate Databricks accounts or regions

## GitHub Secrets Required

You only need **TWO secrets** in your GitHub repository:

| Secret Name | Value | Purpose |
|------------|-------|---------|
| `DATABRICKS_HOST` | `https://dbc-d4e68981-9127.cloud.databricks.com` | Workspace URL |
| `DATABRICKS_TOKEN` | `dapi...` | Authentication token for the workspace |

### ⚠️ Remove These Secrets (Not Needed)

If you previously configured these, you can remove them:
* ❌ `DATABRICKS_TOKEN_UAT` - Not needed with catalog isolation
* ❌ `DATABRICKS_TOKEN_PROD` - Not needed with catalog isolation

## Benefits of Catalog Isolation

### 👍 Advantages

1. **Simplified Authentication**: Single token to manage
2. **Cost-Effective**: No need for multiple workspaces
3. **Easy Data Sharing**: Cross-catalog queries are simple
4. **Unified Governance**: Manage all environments in one place
5. **Resource Sharing**: Compute clusters can be shared across environments

## References

* [Unity Catalog Documentation](https://docs.databricks.com/data-governance/unity-catalog/index.html)
* [DABs Deployment Modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes.html)
