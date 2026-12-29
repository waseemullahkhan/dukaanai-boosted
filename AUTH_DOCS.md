# Firebase Authentication & Authorization Docs

## Overview
DukaanBoost AI uses Firebase Authentication for secure identity management and custom backend dependencies for strict multi-tenant authorization.

## Authentication Flow
1. **Frontend:** The frontend (React) authenticates the user via Firebase Auth (e.g., Email/Password, Google Sign-in).
2. **Token Acquisition:** The frontend retrieves an ID token using getIdToken().
3. **Backend Request:** The frontend sends the ID token in the Authorization: Bearer <token> header for all API requests.
4. **Backend Verification:** The FastAPI backend uses the Firebase Admin SDK to verify the token signature, expiration, and audience.
5. **Membership Resolution:** The backend queries the user_business_memberships table using the verified Firebase uid to resolve the active usiness_id and role.

## Securing Server-Sent Events (SSE)
- **Problem:** Native EventSource in browsers does not support setting custom headers (like Authorization). Passing tokens in URL query parameters (?token=...) is a security risk as they can be logged in server access logs and browser history.
- **Solution:** We enforce fetch-based authorization for the SSE streaming endpoint (/agents/task/{task_id}/stream).
- **Implementation:** The frontend must use a library like @microsoft/fetch-event-source instead of the native EventSource. This allows passing the Authorization: Bearer <token> header securely within the HTTP request.

## Local Testing
- The backend tests mock the Firebase Admin SDK and authentication dependencies to allow testing without requiring live credentials, ensuring CI/CD pipelines run smoothly.
