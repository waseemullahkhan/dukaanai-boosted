# DukaanBoost AI — Phase 8, Step 4.9: Final Production Migration Execution Plan

**Date**: 2026-12-28
**Environment**: Production (`gdp-event-jsjk53`)
**Target Database**: Cloud SQL `dukaanboost-postgres` (`dukaanboost` db in `asia-south1`)
**Migration Plan**: `d72b5143a52d_multi_tenant_upgrade.py`

This document serves as the precise, reviewed execution plan for migrating the existing production Cloud SQL database to the multi-tenant schema and associating the initial legacy business with its legitimate owner.

---

## 1. Production Identity Verification

A secure, read-only audit script (`audit_db_v2.py`) was executed via the Cloud SQL Auth Proxy to verify the production environment. 

- **Project ID**: `gdp-event-jsjk53`
- **Instance**: `dukaanboost-postgres` (Port 5434 locally mapped)
- **Database**: `dukaanboost`
- **PostgreSQL Version**: PostgreSQL 15.20
- **Intended Legacy Business Identity**: 
  - Business Name: CraftLoom Studio (Demo Store)
  - Merchant Name: Amina Tariq
  - Email: demo-owner@dukaanboost.example
  - **`is_sample_profile`**: `True` (Confirmed)
- **Firebase UID Verification**: The programmatic verification of the intended Firebase UID was attempted securely via the Firebase Admin SDK using Application Default Credentials. However, the `Identity Toolkit API` is currently disabled in the GCP project `gdp-event-jsjk53`, which prevented the SDK from resolving the user by email. This must be resolved prior to the final bootstrap execution.

## 2. Current Schema and Record Counts

The Alembic `alembic_version` table is currently not found, indicating the database is completely pristine and operating on the initial generated schema.

| Table | Record Count |
| :--- | :--- |
| `business_profiles` | 1 |
| `products` | 9 |
| `revenue_snapshots` | 29 |
| `activity_logs` | 6 |
| `profit_scenarios` | 2 |
| `campaigns` | 2 |
| `customers` | 3 |
| `agent_tasks` | 6 |
| **Total** | **58** |

## 3. Migration Compatibility Assessment

The migration `d72b5143a52d_multi_tenant_upgrade.py` is fully compatible with the current production schema:
- It uses safe `batch_alter_table` commands.
- It injects the missing `business_id` columns securely.
- It performs the data backfill for the existing 58 child records before imposing `NOT NULL` constraints.
- It establishes the `user_business_memberships` table for tenant relationships.
- The rollback behavior (`downgrade()`) correctly and safely removes the foreign keys and drops the `user_business_memberships` table.

## 4. Owner Bootstrap Readiness

The CLI script `backend/scripts/bootstrap_initial_owner.py` has been fully developed, remediated, and tested locally.
- **Firebase Validation:** Implements strict checking of the target Firebase UID via `firebase_admin`.
- **Business Identity:** Specifically selects only a business where `is_sample_profile == True`, preventing accidental claims against newly registered non-legacy tenants.
- **Database Safeguards:** It checks `engine.dialect.name == "postgresql"` and `engine.url.database == "dukaanboost"` when `APP_ENV=production`.
- **Membership Safeguards:** Detects and prevents conflicting role assignments and preserves idempotency.
- **Dry-run by default:** Requires both `--execute` and `--production-override` flags to commit the transaction.

## 5. Backup and Recovery Procedure

**Pre-Migration Requirement:**
An explicit on-demand backup **must** be created from the Google Cloud Console (or via `gcloud sql backups create --instance=dukaanboost-postgres`) immediately before executing the migration.

**Recovery Procedure:**
1. If the Alembic migration crashes mid-execution (e.g., locking issue or syntax error), PostgreSQL will automatically roll back the transaction. No action is required.
2. If the Alembic migration succeeds, but the application begins failing due to an unforeseen incompatibility, **DO NOT run `alembic downgrade`**. Doing so would drop the `user_business_memberships` table and `business_id` columns, causing permanent data loss for any user who registered post-migration. 
3. Instead, you must **restore the Cloud SQL instance** from the on-demand backup created immediately prior to the migration to fully preserve the original 58 legacy records in their pristine state.

## 6. Cloud Run Remediation Checklist

Before public production use, the following dependencies and configurations must be deployed to the `dukaanboost-api` Cloud Run service:

- [ ] **Identity Toolkit API**: Enable the Identity Toolkit API in Google Cloud to allow the Firebase Admin SDK to communicate with Firebase Auth.
- [ ] **Disable Mock Data**: Explicitly set the environment variable `USE_MOCK_DATA=False`.
- [ ] **Configure CORS**: Define the `CORS_ORIGINS` variable matching the production frontend's domain.
- [ ] **GCP Project Config**: Ensure `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION` environment variables are explicitly defined.
- [ ] **Deploy Auth Middleware**: Deploy the FastAPI application code containing the `Depends(get_current_user)` authentication middleware to protect endpoints.
- [ ] **Rate Limiting**: Ensure `slowapi` or similar rate limiting is active for AI endpoints to prevent abuse.

## 7. Exact Proposed Execution Order

1. Enable the **Identity Toolkit API** in Google Cloud.
2. Create an **on-demand backup** of the `dukaanboost-postgres` Cloud SQL instance.
3. Configure the **Cloud SQL Auth Proxy** to route to the production instance locally.
4. Run the production migration: `APP_ENV=production alembic upgrade head`.
5. Execute the initial owner bootstrap (dry-run): 
   `APP_ENV=production python scripts/bootstrap_initial_owner.py --firebase-uid <LEGITIMATE_UID> --production-override`
6. Execute the initial owner bootstrap (commit): 
   `APP_ENV=production python scripts/bootstrap_initial_owner.py --firebase-uid <LEGITIMATE_UID> --execute --production-override`
7. Deploy the remediated Cloud Run service (`dukaanboost-api`) with the missing environment variables (`USE_MOCK_DATA=False`) and the new auth middleware.

## 8. Outstanding Blockers

- The **Identity Toolkit API** is currently disabled, preventing validation of the target Firebase UID.
- The `dukaanboost-api` service configuration is still missing `USE_MOCK_DATA=False`.

## 9. Explicit Confirmation

I explicitly confirm that:
- This audit was completely **READ-ONLY**.
- **No Alembic migrations** were executed.
- **No records** were modified, inserted, or deleted.
- **No owner bootstrap** was performed against production.
- **No Cloud Run** deployments or configuration changes were made.
- **No Firebase users** were created or modified.
- **No secrets or passwords** were altered.
- **The original SQLite database** and data backups remain untouched.
