import re

filepath = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/SECURITY_ARCHITECTURE.md"
with open(filepath, "r", encoding='utf-8') as f:
    content = f.read()

phase_b_update = """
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
"""

content = content.replace("2. **Phase B**: Update SQLAlchemy models (\x08usiness_id, user_business_memberships) and execute the safe DB migration script.", 
"2. **Phase B**: (COMPLETED) Update SQLAlchemy models (`business_id`, `user_business_memberships`), draft safe DB migration script, and validate locally.\n" + phase_b_update)

content = content.replace("\x08", "b").replace("\x07", "a").replace("\x0c", "f").replace("\r\n", "\n")

with open(filepath, "w", encoding='utf-8') as f:
    f.write(content)

