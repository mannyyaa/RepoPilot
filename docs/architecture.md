# RepoPilot — Architecture (Phase 1)

## Style

RepoPilot is a modular monolith with asynchronous background workers. There are no
microservices. All HTTP-facing functionality lives in one FastAPI process; all
long-running work will be delegated to Celery workers communicating over Redis.

## Components

| Component | Responsibility |
| --- | --- |
| FastAPI (`backend/app`) | Authentication, authorization, application APIs, repository management, task lifecycle, approvals, persistence. |
| Celery workers (planned) | Long-running agent workflows, repository indexing, test execution in restricted environments. |
| LangGraph (planned) | Agent orchestration: conditional routing, shared state, bounded retries, checkpoints for replay. |
| PostgreSQL | Single source of truth (relational data); pgvector for repository embeddings later. |
| Redis | Celery broker and event distribution backend for SSE fan-out. |
| Frontend (React/Vite) | Operator console; communicates with versioned REST APIs and (later) SSE streams. |

## Module boundaries (backend)

- `app/core` — configuration (Pydantic Settings), logging, centralized error handling. No domain knowledge.
- `app/db` — declarative base, async engine/session lifecycle. No HTTP concepts.
- `app/api/v1` — versioned HTTP layer. Endpoints are thin; they validate, delegate and respond.
- Domain modules (users, repositories, tasks, workflows) will be added under `app/` as cohesive packages, each owning its models, schemas and service logic. Cross-module access goes through service functions, not raw ORM queries from endpoints.
- `alembic/` — schema migrations; the only place schema changes are defined.

## Key decisions

1. **Async throughout**: async SQLAlchemy with the psycopg driver so the API and future workers share one database access model.
2. **Liveness vs readiness**: `/api/v1/health` asserts the process serves requests; `/api/v1/ready` probes PostgreSQL and Redis and returns 503 when either is unreachable.
3. **Versioned API surface**: everything is namespaced under `/api/v1` from day one.
4. **Restricted execution**: repository code will only ever execute inside sandboxed environments; agents will never run shell commands on the application host directly. The API and workers are the only components with host access.
5. **Observability**: structured JSON logs on stdout from the start; execution evidence and tool traces will be persisted, never fabricated.
6. **Human approval**: pull request creation always passes through an explicit human approval gate.

## Phase 1 layout

```
backend/
  app/core/         config, logging, error handling
  app/db/           base + async session
  app/api/v1/       health/ready endpoints
  alembic/          initial migration (users table)
  tests/            health, config, live service checks
frontend/
  src/              landing page + backend status card
docker-compose.yml postgres (pgvector), redis
```

Agents, Celery, LangGraph, GitHub integration and indexing are intentionally absent in Phase 1.
