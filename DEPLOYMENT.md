# DukaanBoost AI - Deployment Readiness (Google Cloud Run)

This document outlines the prerequisites, configurations, and steps required for deploying DukaanBoost AI to **Google Cloud Run** with **Cloud SQL PostgreSQL**.

## 1. Required Google Cloud Services

Ensure the following Google Cloud APIs are enabled in your GCP project:
- **Cloud Run API** (un.googleapis.com)
- **Artifact Registry API** (rtifactregistry.googleapis.com)
- **Cloud Build API** (cloudbuild.googleapis.com)
- **Cloud SQL Admin API** (sqladmin.googleapis.com)
- **Secret Manager API** (secretmanager.googleapis.com)
- **Vertex AI API** (iplatform.googleapis.com)

## 2. Infrastructure & Database

The backend is fully configured to connect to Cloud SQL PostgreSQL using Unix sockets.

- **Cloud SQL Instance:** gdp-event-jsjk53:asia-south1:dukaanboost-postgres
- **Database:** dukaanboost
- **Database User:** dukaanboost_app
- **Secret Manager:** DUKAANBOOST_DB_PASS (Holds the password)

## 3. Service Account & IAM Permissions

The Cloud Run revision must execute as a custom Service Account (e.g., dukaanboost-run@gdp-event-jsjk53.iam.gserviceaccount.com) with the following IAM roles:
- oles/cloudsql.client (To connect securely to Cloud SQL via Auth Proxy)
- oles/secretmanager.secretAccessor (To read the database password)
- oles/aiplatform.user (To invoke Vertex AI / Gemini models)

*Do not use the default Compute Engine service account.*

## 4. Environment Variables

The backend requires the following environment variables in production:
- APP_ENV=production
- DEBUG=False
- CORS_ORIGINS (Set to the deployed frontend domain)
- AI_PROVIDER=vertex
- GOOGLE_CLOUD_PROJECT=gdp-event-jsjk53
- GOOGLE_CLOUD_LOCATION=asia-south1

**Database Configuration variables:**
- CLOUD_SQL_CONNECTION_NAME=gdp-event-jsjk53:asia-south1:dukaanboost-postgres
*(Note: DB_PASS is injected from Secret Manager)*

## 5. Deployment Command

Use the following gcloud command to deploy the FastAPI backend:

\\\ash
gcloud run deploy dukaanboost-api \\
  --source ./backend \\
  --region asia-south1 \\
  --project gdp-event-jsjk53 \\
  --service-account dukaanboost-run@gdp-event-jsjk53.iam.gserviceaccount.com \\
  --add-cloudsql-instances gdp-event-jsjk53:asia-south1:dukaanboost-postgres \\
  --set-env-vars APP_ENV=production,DEBUG=False,CLOUD_SQL_CONNECTION_NAME=gdp-event-jsjk53:asia-south1:dukaanboost-postgres,AI_PROVIDER=vertex \\
  --set-secrets DB_PASS=DUKAANBOOST_DB_PASS:latest \\
  --allow-unauthenticated
\\\

## 6. Health Checks & Monitoring

- **Health Check Endpoint:** The backend exposes /health. In production, this endpoint securely reports if the database is running on PostgreSQL.
- **Initialization Guard:** Setting APP_ENV=production automatically blocks destructive actions (create_all() and data seeding). Do not change this flag in production.

## 7. Frontend Deployment

The Vite/React frontend should be deployed using **Firebase Hosting** or **Cloud Storage + Load Balancer**.
Ensure VITE_API_URL is set to the deployed backend Cloud Run URL during the frontend build step.
