# DukaanBoost AI

**Your AI Growth Team for Smarter Business.**

DukaanBoost AI is a modern, responsive SaaS platform designed to help small businesses, online sellers, and independent merchants analyze products, research market opportunities, generate marketing campaigns, understand profitability, and engage customers.

> **Phase 7 Status**: Complete. Optimization, Security audits, and Deployment readiness docs (`DEPLOYMENT.md`) added. Backend incorporates robust timeout and SSE fixes. Frontend chunks optimized. SQLite persistence and Google Vertex AI integrations fully functional.

---

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui-style components (Radix UI + CVA), Lucide React icons, Recharts, React Router
- **Backend**: Python 3.11+, FastAPI, Pydantic v2, pydantic-settings, Uvicorn
- **Testing**: pytest + httpx (FastAPI TestClient), TypeScript type-check & Vite production build
- **Deployment Prep**: Cloud Run–ready Dockerfiles for both `frontend/` (nginx on port 8080) and `backend/` (uvicorn respecting `$PORT`)

---

## Project Structure

```text
dukaanboost-ai/
├── frontend/
│   ├── public/               # Static favicon
│   ├── src/
│   │   ├── assets/           # Brand & media assets
│   │   ├── components/
│   │   │   ├── common/       # Logo, SampleDataBanner, ErrorState, Skeleton, ThemeToggle
│   │   │   ├── dashboard/    # KPI cards, RevenueChart, RecentActivity, TopProducts, AiInsights, QuickActions
│   │   │   ├── layout/       # Sidebar, Header, MobileNav
│   │   │   └── ui/           # Reusable shadcn/ui-style primitives
│   │   ├── config/           # env.ts (API URL), navigation.ts (11 sidebar routes)
│   │   ├── hooks/            # useDashboardData.ts, useTheme.ts
│   │   ├── layouts/          # DashboardLayout.tsx
│   │   ├── lib/              # utils.ts (class merging & formatting)
│   │   ├── pages/            # OverviewPage, PlaceholderPage, SettingsPage
│   │   ├── services/         # Centralized REST API client (api.ts)
│   │   ├── types/            # TypeScript contracts matching FastAPI schemas
│   │   ├── App.tsx
│   │   ├── index.css         # Light (default) & dark theme CSS tokens
│   │   └── main.tsx
│   ├── .env.example
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── backend/
│   ├── app/
│   │   ├── api/routes/       # health.py, dashboard.py, products.py, business.py
│   │   ├── api/router.py     # Central /api router
│   │   ├── core/             # config.py (env settings), exceptions.py (JSON errors)
│   │   ├── data/             # mock_data.py (fictional Phase 1 sample data)
│   │   ├── models/           # domain.py
│   │   ├── schemas/          # Pydantic v2 response schemas
│   │   ├── services/         # Business logic layer
│   │   └── main.py           # FastAPI app factory & CORS setup
│   ├── tests/                # test_api.py (pytest suite)
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── docs/
│   └── architecture.md
├── .gitignore
├── PROJECT_STATUS.md
└── README.md
```

---

## Windows Setup Instructions (PowerShell)

### Prerequisites

- **Python 3.11+** (`python --version`)
- **Node.js 20+** (`node --version`)
- Note: On Windows systems where PowerShell script execution policy blocks `npm.ps1`, use `npm.cmd` instead of `npm` (or `npx.cmd` instead of `npx`).

---

### 1. Start the Backend (FastAPI)

Open a PowerShell terminal:

```powershell
cd e:\Antigravity\my-first-project\dukaanboost-ai\backend

# (First time only) Create virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt

# (Optional) Copy environment example to .env if you want to customize settings
Copy-Item .env.example .env

# Run the FastAPI server with auto-reload
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- **Backend API Base URL**: `http://127.0.0.1:8000` (also `http://localhost:8000`)
- **Swagger / OpenAPI Docs**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

Run backend automated tests:

```powershell
cd e:\Antigravity\my-first-project\dukaanboost-ai\backend
.\.venv\Scripts\pytest.exe -v
```

---

### 2. Start the Frontend (React + Vite)

Open a **second** PowerShell terminal:

```powershell
cd e:\Antigravity\my-first-project\dukaanboost-ai\frontend

# (First time only) Install dependencies
npm.cmd install

# (Optional) Copy environment example to .env to customize VITE_API_BASE_URL
Copy-Item .env.example .env

# Start Vite dev server
npm.cmd run dev
```

- **Local Frontend URL**: `http://localhost:5173`

Build & type-check the frontend for production:

```powershell
cd e:\Antigravity\my-first-project\dukaanboost-ai\frontend
npm.cmd run lint
npm.cmd run build
```

---

## Implemented REST Endpoints (Phase 1)

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Service health status, version, environment, `ai_connected: false` |
| `GET` | `/api/dashboard/summary?period=30d` | Fictional KPIs, revenue/profit chart series (`7d`, `30d`, `6m`, `1y`), top products, activity, static AI preview insights, sample notifications |
| `GET` | `/api/products` | Fictional product catalog with optional `search`, `category`, `status`, and `sort` query params |
| `GET` | `/api/products/{product_id}` | Single sample product lookup (returns structured `404` JSON if missing) |
| `GET` | `/api/business/profile` | Fictional merchant store profile |

---

## Environment Variables

### Backend (`backend/.env.example`)
- `APP_NAME`, `APP_VERSION`, `APP_ENV`, `DEBUG`
- `HOST`, `PORT`, `API_PREFIX`
- `CORS_ORIGINS` (comma-separated, defaults to `http://localhost:5173,http://127.0.0.1:5173`)
- `DATABASE_URL` (SQLite file path)
- `AI_PROVIDER` (mock or vertex)
- `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION` (Required if AI_PROVIDER=vertex)

### Setting up Vertex AI
1. Install Google Cloud CLI (`gcloud`).
2. Run `gcloud auth application-default login` to set up ADC for local dev.
3. Ensure the project has the Vertex AI API enabled.
4. Set `AI_PROVIDER=vertex` in `backend/.env`.

### Frontend (`frontend/.env.example`)
- `VITE_API_BASE_URL` (defaults to `http://localhost:8000` if unset)
- `VITE_APP_NAME`, `VITE_APP_PHASE`
