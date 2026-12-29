# DukaanBoost AI - Phase G: Production Migration Readiness Report

**Date:** 2026-12-28
**Environment:** Production (`gdp-event-jsjk53`)
**Target Database:** Cloud SQL `dukaanboost-postgres` (Region: `asia-south1`)
**Migration Script:** `d72b5143a52d_multi_tenant_upgrade.py`

This audit was conducted strictly as a **READ-ONLY** inspection of the production environment to ensure readiness for the multi-tenant Alembic migration (Phase B). Production data, configurations, and the original SQLite database were **NOT** modified.

---

## 1. Migration Compatibility Findings

**Files Inspected:**
- `d72b5143a52d_multi_tenant_upgrade.py`
- `app/core/config.py`
- `app/core/database.py`

The Phase B Alembic migration is fully compatible with the production database. 
- It uses `batch_alter_table` and standard SQL schema mutations.
- The migration correctly handles the `business_id` ownership backfill for the existing 58 records without destructive operations like `DROP TABLE` or `TRUNCATE`.
- PostgreSQL 15 compatibility was explicitly rehearsed and proven in Phase F.

## 2. Production Schema and Record-Count Verification

A read-only connection was established securely via Cloud SQL Auth Proxy to inspect the production database state.

**Database Version:** PostgreSQL 15.20

**Schema Verification:**
- Alembic `alembic_version` table is currently **NOT found** (expected, as migrations have not been applied yet).
- All 8 expected tables exist in the `public` schema.

**Record Counts:**
- `business_profiles`: 1
- `products`: 9
- `revenue_snapshots`: 29
- `activity_logs`: 6
- `profit_scenarios`: 2
- `campaigns`: 2
- `customers`: 3
- `agent_tasks`: 6
- **Total Records:** 58

**Conclusion:** The production database exactly matches the expected 58-record fixture and the pre-migration schema tested during Phase F.

## 3. Tenant Ownership and Initial-Owner Bootstrap Design

**Analysis of `SECURITY_ARCHITECTURE.md`:**
- **Zero Authentication:** The database currently has a flat, global data model with no tenant isolation.
- **Tenant Identification:** The initial owner's identity will be managed by Firebase Authentication.

**Bootstrap Plan:**
1. A legitimate user will register on the frontend, generating a unique Firebase UID.
2. Instead of exposing a public endpoint to "claim" the existing business, the owner bootstrap will be conducted as a **controlled, one-time offline process** (e.g., an admin CLI script).
3. This script will explicitly map the owner's `firebase_uid` to the existing `business_profiles.business_id` by inserting a record into the `user_business_memberships` table with the `owner` role.
4. **Security Risk Mitigated:** Public registrants will be blocked from inadvertently or maliciously claiming the original 58 records. New users will simply generate fresh `business_profiles` and corresponding memberships.

## 4. Backup and Recovery Plan

**Pre-Migration Requirement:**
- An **on-demand backup** of the Cloud SQL instance must be explicitly triggered from the Google Cloud Console (or via `gcloud sql backups create`) immediately before the migration.

**Recovery Strategy:**
- If the Alembic migration fails during execution (e.g., due to lock timeouts), the transaction will roll back.
- If the migration succeeds but the application fails in a way that corrupts data, an **instance restoration from the on-demand backup** is required.
- **Why Downgrading is Risky:** Executing `alembic downgrade` after production data has been written under the new schema will execute destructive `DROP COLUMN` commands for `business_id` and drop the `user_business_memberships` table. This permanently destroys the multi-tenant mapping of newly created records. Therefore, a full database restore is the preferred recovery path if an architectural failure occurs post-migration.

## 5. Outstanding Cloud Run Security Issues

An inspection of the deployed `dukaanboost-api` Cloud Run configuration revealed several critical findings:

1. **Missing `USE_MOCK_DATA` Variable:**
   The `APP_ENV=production` variable is set, but `USE_MOCK_DATA=False` is **missing** from the environment variables. The codebase defaults `use_mock_data = True`, meaning the production application is currently serving static mock data instead of reading from PostgreSQL.
2. **Missing `CORS_ORIGINS`:**
   No CORS origins are explicitly configured, potentially exposing the API to cross-origin requests from any frontend.
3. **No Authentication Middleware Deployed:**
   The FastAPI application currently running on Cloud Run lacks Firebase JWT validation dependencies. All endpoints remain globally exposed without tenant isolation.
4. **Unauthenticated Invocation:**
   The Cloud Run service allows unauthenticated invocations (expected network-level behavior), but the application-level security has not yet been deployed to restrict access.

## 6. Exact Files Inspected
- `backend/alembic/versions/d72b5143a52d_multi_tenant_upgrade.py`
- `backend/app/core/config.py`
- `backend/app/core/database.py`
- `backend/SECURITY_ARCHITECTURE.md`
- `backend/requirements.txt`
- `audit_db.py` (Local read-only DB inspection script)

## 7. All Unresolved Risks
- **Deployment Misconfiguration:** Until `USE_MOCK_DATA=False` is set in Cloud Run, the application will not use the migrated PostgreSQL database.
- **Downtime Risk:** Applying the migration and deploying the auth middleware must be synchronized closely. Deploying auth without the migrated DB will crash endpoints, and migrating the DB without auth leaves the API serving data without enforcing the new `business_id` required constraints.

## 8. Confirmation of Safety Constraints
I explicitly confirm that:
- Production data was **NOT** modified.
- Cloud SQL schema and configurations were **NOT** modified.
- Cloud Run configurations were **NOT** modified.
- The original SQLite database was **NOT** modified.
- Secrets and passwords were **NOT** exposed or printed to logs.
- The environment was inspected in a strictly **READ-ONLY** capacity.
