# DukaanBoost AI - Authentication Architecture

## 1. Firebase Project Configuration
- **Firebase Project**: A Firebase project must be created and linked to the Google Cloud Project (gdp-event-jsjk53).
- **Firebase Authentication**: Enable Email/Password or desired OAuth providers in the Firebase Console.
- **Frontend SDK**: The React frontend must initialize the Firebase JS SDK with the public config object (apiKey, authDomain, projectId) to handle user login.

## 2. Cloud Run Service Account Requirements
- The backend relies on the Cloud Run service identity (dukaanboost-run@gdp-event-jsjk53.iam.gserviceaccount.com).
- No service-account JSON keys are necessary. Do not download or embed JSON keys.

## 3. ADC Authentication Approach
The backend utilizes Application Default Credentials (ADC) to initialize the Firebase Admin SDK.
- When irebase_admin.initialize_app() is called without credentials, it automatically discovers ADC on Google Cloud Run.
- In local development, GOOGLE_APPLICATION_CREDENTIALS must point to a developer's local ADC or service account JSON. If ADC is absent, the backend handles the error gracefully to prevent crash loops, but auth validation will return 401 Unauthorized.

## 4. Token Verification Flow
1. **Frontend**: Obtains a short-lived ID Token (JWT) from Firebase upon successful login.
2. **Request**: The frontend attaches the token in the HTTP Authorization: Bearer <token> header.
3. **Backend Middleware/Dependency**: pp.core.auth.get_current_user extracts the token.
4. **Validation**: uth.verify_id_token(token, check_revoked=True) validates the cryptographic signature, audience, issuer, expiration, and checks if the token has been revoked. Custom claims (like admin roles) are ignored in favor of backend membership records.
5. **Success**: Returns a FirebaseUser object containing the uid.
6. **Failure**: Returns a fast HTTP 401 Unauthorized. The backend explicitly rejects user-supplied UIDs in bodies or query parameters.

## 5. Error Handling
- **Missing Token**: Returns 401 Unauthorized ("Missing Authorization bearer token").
- **Expired Token**: Returns 401 Unauthorized ("Token has expired").
- **Revoked Token**: Returns 401 Unauthorized ("Token has been revoked").
- **Invalid Token**: Returns 401 Unauthorized ("Invalid authentication token").
- **Missing UID**: Returns 401 Unauthorized ("Token missing UID claim").

## 6. Future Endpoint Protection Plan (Subsequent Phases)
In upcoming phases, the get_current_user dependency will be applied to API routers.
- **Data Isolation**: A usiness_id will be introduced. get_current_user will resolve to user memberships to authorize access to specific usiness_id resources.
- **Existing CRUD**: Will be refactored to filter by usiness_id.
- **SSE Streaming**: For /api/agents/task/{task_id}/stream, we will absolutely not put the ID token in URL query parameters. Instead, we will implement Fetch-based streaming where standard headers can be passed, or generate a short-lived, single-use stream ticket. The existing implementation has not yet been modified.
