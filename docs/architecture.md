# DukaanBoost AI — Phase 1 Architecture

## Overview

DukaanBoost AI is architected as a decoupled full-stack web application designed for straightforward local development and future Google Cloud Run deployment.

```
┌─────────────────────────────────┐      REST / JSON (CORS)      ┌─────────────────────────────────┐
│     Frontend (React + Vite)     │ ───────────────────────────▶ │       Backend (FastAPI)         │
│  TypeScript · Tailwind · Radix  │   VITE_API_BASE_URL          │   Pydantic v2 · Uvicorn         │
│  Recharts · Lucide · Router     │ ◀─────────────────────────── │   Routes → Services → Data      │
└─────────────────────────────────┘                              └─────────────────────────────────┘
       Future Cloud Run Service                                         Future Cloud Run Service
         (nginx on port 8080)                                            (uvicorn on port $PORT)
```

## Phase 1 Boundaries

- **Included**: Responsive dashboard UI shell, light/dark theme tokens, 11 navigation routes, Overview dashboard powered by mock FastAPI endpoints, Settings readout, Pydantic schemas, consistent API envelopes, structured error handling, automated backend tests, Cloud Run–ready Dockerfiles.
- **Deferred (Not Connected)**: AI agents, Gemini / Vertex AI, database persistence, authentication, Shopify/Firebase integrations, billing, cloud deployment.

## Backend Layering

| Layer | Directory | Responsibility |
| --- | --- | --- |
| Entrypoint | `backend/app/main.py` | App factory, CORS middleware, exception handler & router registration |
| Config & Errors | `backend/app/core/` | Environment settings (`pydantic-settings`) and JSON error handlers |
| API Routes | `backend/app/api/routes/` | HTTP parameter validation, status codes, response envelopes |
| Services | `backend/app/services/` | Business logic, filtering, sorting, aggregation |
| Schemas | `backend/app/schemas/` | Pydantic request/response contracts |
| Models | `backend/app/models/` | Internal domain types & literals |
| Mock Data | `backend/app/data/` | Clearly labelled fictional Phase 1 dataset |

## Frontend Layering

| Layer | Directory | Responsibility |
| --- | --- | --- |
| Config | `frontend/src/config/` | Centralized env vars (`env.ts`) and sidebar route definitions (`navigation.ts`) |
| Types | `frontend/src/types/` | TypeScript interfaces matching FastAPI Pydantic schemas |
| Services | `frontend/src/services/` | Centralized `fetch` client reading `VITE_API_BASE_URL` |
| Hooks | `frontend/src/hooks/` | Data-fetching states (`AbortController`) and theme persistence |
| Layouts | `frontend/src/layouts/` | Persistent sidebar, sticky header, mobile drawer, outlet shell |
| UI Primitives | `frontend/src/components/ui/` | Reusable shadcn/ui-style components (Button, Card, Badge, Input, Avatar, DropdownMenu) |
| Features | `frontend/src/components/dashboard/` | KPI cards, Recharts revenue overview, activity feed, top products, sample AI panel, quick actions |
| Pages | `frontend/src/pages/` | Overview dashboard, honest future-phase placeholders, Settings page |

## API Response Contract

Success responses return:
```json
{
  "success": true,
  "data": { ... },
  "meta": {
    "timestamp": "2026-12-26T...",
    "is_sample_data": true,
    "data_notice": "Fictional sample data for Phase 1 preview only...",
    "api_version": "0.1.0"
  }
}
```

Error responses return:
```json
{
  "success": false,
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Product 'xyz' was not found.",
    "status": 404,
    "details": { ... }
  },
  "meta": {
    "timestamp": "2026-12-26T...",
    "is_sample_data": true
  }
}
```
