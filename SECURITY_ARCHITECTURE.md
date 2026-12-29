# DukaanBoost AI - Security Architecture

## Multi-Tenant Isolation
DukaanBoost AI uses a strict multi-tenant database schema implemented in PostgreSQL.
- Every API route requires a valid Firebase Authentication ID token.
- The user_business_memberships table maps Firebase users (uid) to usiness_id and their specific ole (e.g., owner, manager, viewer).
- All service layer queries explicitly filter using .where(Model.business_id == business_id).
- No cross-tenant queries are allowed. Temporary limit(1) fallback fetches have been completely removed.

## Authentication & Identity
- **Provider:** Firebase Authentication.
- **Backend Verification:** Firebase Admin SDK (Python) validates tokens securely using Application Default Credentials (ADC) without hardcoding secrets.
- **Enforcement:** The dependency get_current_business acts as an absolute gatekeeper for all API routes (except /health). It guarantees that only authorized members of a workspace can access its data.

## Server-Sent Events (SSE) Streaming
- SSE streams (for real-time agent updates) do NOT accept tokens in URL query strings.
- Frontend clients must utilize fetch-based streaming (e.g., @microsoft/fetch-event-source) to send the Authorization: Bearer <token> header, ensuring tokens remain secure and out of server access logs.

## Protection of AI Endpoints
- Agent task execution and generative AI API endpoints (/agents/task, /ai/*) require full Firebase authentication and business context matching.
- Agents isolate memory and workspace tools per business.

## Audit Logs (Future Phase)
- Critical data mutation actions (e.g., creating/deleting products, recalculating scenarios) will be logged to ctivity_logs referencing the acting uid and usiness_id for compliance.
