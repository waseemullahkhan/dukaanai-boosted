# DukaanBoost AI - Architecture Audit & Security Plan

## 1. Existing Architecture Findings
After reviewing the deployed FastAPI backend and SQLite/PostgreSQL schema, the following architectural gaps exist:
- **Zero Authentication**: The application currently has no auth middleware, dependencies, or token validation.
- **Flat Global Data Model**: Models (BusinessProfileModel, ProductModel, CustomerModel, etc.) lack ownership columns (e.g., business_id or user_id). All 58 migrated records are effectively "global."
- **Data Access Vulnerability**: All CRUD operations retrieve and mutate data globally without tenant isolation. 
- **Mock Data Override**: USE_MOCK_DATA=True is currently active, which overrides PostgreSQL reads with static data.

## 2. Authentication Recommendation
**Solution: Firebase Authentication**
Firebase Authentication is the optimal choice for this SaaS architecture because it provides secure, out-of-the-box UI for the React frontend and stateless, low-latency JWT validation for the FastAPI backend.

- **Frontend Flow**: Users register/login via the Firebase JS SDK on the Vite frontend, which issues a short-lived ID token (JWT).
- **Backend Flow**: The frontend attaches the token via the Authorization: Bearer <token> header.
- **FastAPI Validation**: A FastAPI dependency (Depends(get_current_user)) uses the Firebase Admin SDK to decode and verify the token signature, issuer, audience, expiry, and revocation where appropriate.
- **ADC Configuration**: The Firebase Admin SDK will initialize using Application Default Credentials (ADC) tied to the Cloud Run service identity (dukaanboost-run). **No service-account JSON keys will be uploaded or embedded.**
- **Error Handling**: 
  - Missing/Expired Token -> HTTP 401 Unauthorized
  - Valid Token but cross-tenant request -> HTTP 403 Forbidden

## 3. Multi-Tenant Data Isolation Design
To achieve true multi-tenant data isolation, we must implement a robust membership ownership model:

- **Tenant Record**: The business_profiles table acts as the tenant workspace.
- **Membership Mapping**: A new user_business_memberships table will map a user's Firebase UID to a business_id along with their 
ole (e.g., owner, admin, viewer). This supports multiple users per business and one user managing multiple businesses.
- **Child Records**: Add a business_id (UUID or String) column to every database child model (products, customers, campaigns, activity_logs, profit_scenarios, 
evenue_snapshots, agent_tasks).
- **Enforcement**: Every SQLAlchemy query must join or verify against the authenticated user's memberships and explicitly filter child records by business_id.

## 4. Endpoint Security Matrix

| Endpoint / Route | Classification | Authorization Strategy |
| :--- | :--- | :--- |
| GET /health | **Public** | No auth required. Returns system liveness. |
| GET /openapi.json | **Public** | No auth required. |
| GET /api/business/profile | **Business-owner** | Requires Firebase JWT. Resolves to user's memberships. |
| GET /api/dashboard/* | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| * /api/products/* | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| * /api/profit/* | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| * /api/campaigns/* | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| * /api/customers/* | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| POST /api/ai/* | **Business-owner** | Requires Firebase JWT. Subject to strict AI quotas. |
| POST /api/agents/task | **Business-owner** | Requires Firebase JWT. Scoped to business_id. |
| GET /api/agents/task/{id}/stream | **Business-owner** | **Fetch-based streaming with Auth Header**, or a short-lived single-use stream ticket. (No Firebase ID tokens in URL query params). |

## 5. Additional Protections
- **API Rate Limiting**: Implement slowapi to enforce strict rate limits (e.g., 10 req/min for AI generation routes) to prevent abuse.
- **AI Quotas**: Track AI usage per business_id in a new ai_usage_logs table to prevent runaway billing on Google Vertex AI.
- **Secure CORS**: Update the Cloud Run CORS_ORIGINS env var to exclusively match the production frontend domain.
- **Cloud Run IAM vs App Auth**: Cloud Run will remain --allow-unauthenticated (network level), while FastAPI + Firebase handles the actual identity security (application level).

## 6. Safe Migration & Compatibility Plan
To securely migrate the existing 58 records in the PostgreSQL database without data loss:
1. **Schema Update**: Run an Alembic migration to add business_id columns to child tables and create the user_business_memberships table.
2. **Backfill Existing Data**: Run a script to assign a hardcoded business_id (e.g., demo-workspace-001) to all 58 existing records. Alter the columns to NOT NULL.
3. **Admin Bootstrapping**: Bootstrap the initial administrator through a controlled, **one-time offline process** (e.g., a CLI script). The administrator's Firebase UID will be explicitly verified and mapped to the demo-workspace-001 workspace. **No public bootstrap endpoint will be exposed.**
4. **Future Tenants**: Any new merchant registering will generate a completely fresh, isolated business_id and an owner membership record.

## 7. Testing Plan
The implementation will be validated by the following test scenarios:
- **Auth Validity**: Valid tokens succeed; missing, expired, or malformed tokens fail with 401 Unauthorized. Firebase Admin SDK validation properties (signature, expiry, audience) are tested.
- **Cross-Tenant Prevention**: User A attempting to fetch, modify, or delete User B's records fails with 403 Forbidden or 404 Not Found.
- **Agent Orchestration**: SSE streaming securely validates using Fetch-based streaming headers or short-lived tickets, ensuring tokens are not leaked in URLs.
- **Rate Limiting**: Bursting AI requests trigger a 429 Too Many Requests response.

## 8. Implementation Phases
1. **Phase A**: Add Firebase Auth dependencies and FastAPI middleware (using ADC).
2. **Phase B**: (COMPLETED) Update SQLAlchemy models (`business_id`, `user_business_memberships`), draft safe DB migration script, and validate locally.

## Phase B: Multi-Tenant Database Schema Update

The multi-tenant schema has been designed and validated.

### 1. Model Changes
- **BusinessProfileModel**: Added `business_id` (String UUID, unique).
- **UserBusinessMembershipModel**: Created to map `firebase_uid` to `business_id` with `role` and `status`. Enforces unique constraint `uq_user_business`.
- **Child Models**: Added `business_id` as a required `ForeignKey` to `products`, `customers`, `profit_scenarios`, `campaigns`, `activity_logs`, `agent_tasks`, and `revenue_snapshots`.

### 2. Migration Execution Sequence
A safe, reversible Alembic migration (`d72b5143a52d_multi_tenant_upgrade.py`) has been drafted and tested on a local SQLite database using `batch_alter_table` for SQLite compatibility.

**Sequence:**
1. Generate UUID for the existing `business_profiles` record.
2. Create `user_business_memberships` table.
3. Add nullable `business_id` to all child tables.
4. Backfill `business_id` in child tables to match the `business_profiles` record.
5. Verify no orphaned child records remain.
6. Alter `business_id` in child tables to be `NOT NULL` with Foreign Key constraints.

**Important Constraints Applied:**
- The production database was **NOT** modified during this phase.
- No `DROP TABLE`, `DROP COLUMN`, or `TRUNCATE` operations are used in the migration.
- Administrator bootstrapping remains a controlled, one-time offline process to prevent unauthorized claiming of the existing 58 records.

### 3. Rollback Strategy
The `downgrade` function in the Alembic migration removes the `user_business_memberships` table and drops the `business_id` column from all models using `batch_alter_table`, safely reverting the schema to the pre-multi-tenant state without destroying data.

3. **Phase C**: Update all FastAPI routes to depend on get_current_user and enforce membership authorization.
4. **Phase D**: Integrate Firebase UI on the React frontend and implement fetch-based streaming.
5. **Phase E**: Deploy securely to Cloud Run with updated environment variables (USE_MOCK_DATA=False).
