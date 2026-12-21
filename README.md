# RepoPilot

RepoPilot is a self-hostable, policy-driven autonomous software engineering platform.
It connects to GitHub repositories, investigates issues, understands codebases,
proposes fixes, runs tests and security scans, and opens human-approved pull requests.

Current status: **Phase 1 — foundation** (API skeleton, database migrations, health
monitoring UI, local infrastructure). Agents and workflow orchestration are planned
for later phases — see `docs/roadmap.md`.

## Stack

- **Backend**: Python 3.12+, FastAPI, Pydantic Settings, SQLAlchemy (async, psycopg), Alembic, PostgreSQL (+pgvector), Redis.
- **Frontend**: React, TypeScript, Vite, Tailwind CSS.
- **Infrastructure**: Docker Compose (PostgreSQL with pgvector, Redis).

## Local setup

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker (for PostgreSQL and Redis)

### 1. Start backing services

```bash
cp .env.example .env
docker compose up -d
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -e . --group dev
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the landing page shows live backend connection status
from `GET /api/v1/health`.

## Configuration

All settings are environment-driven; see `.env.example`. Backend variables use the
`REPOPILOT_` prefix (e.g. `REPOPILOT_DATABASE_URL`, `REPOPILOT_REDIS_URL`,
`REPOPILOT_CORS_ORIGINS`); the frontend backend URL is `VITE_API_URL`.

## Health endpoints

- `GET /api/v1/health` — liveness.
- `GET /api/v1/ready` — readiness; probes PostgreSQL and Redis, returns 503 when degraded.

## Testing

```bash
# Backend
cd backend && .venv/bin/pytest && .venv/bin/ruff check .

# Frontend build/typecheck
cd frontend && npm run build

# Frontend-to-backend integration (requires backend running)
cd frontend && REPOPILOT_BACKEND_URL=http://localhost:8000 npm run check:backend
```

Note: tests that require live PostgreSQL/Redis are skipped automatically (and reported
as skipped) when those services are not reachable.

## Repository layout

```
backend/    FastAPI application, Alembic migrations, pytest suite
frontend/   React + Vite + Tailwind application
docs/      architecture.md, roadmap.md
.kiro/      agent steering rules
```
