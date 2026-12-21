# RepoPilot — Roadmap

## Phase 1 — Foundation (this phase)

- FastAPI skeleton: versioned API router, health and readiness endpoints, centralized errors, structured logging, Pydantic Settings configuration, env-based CORS.
- Async SQLAlchemy + Alembic with initial `users` migration.
- React/Vite/Tailwind frontend with landing page and backend health status.
- Docker Compose for PostgreSQL (pgvector) and Redis with healthchecks and persistent volumes.
- Pytest suite; frontend build verification.

## Phase 2 — Authentication and user management

- User registration, login, sessions/token issuance, password hashing.
- User ORM models wired to the migrated table; user-scoped authorization middleware.

## Phase 3 — Repository connectivity and indexing

- GitHub App installation flow, repository registration API.
- Repository ingestion into restricted storage; tree-sitter/ripgrep powered code intelligence; dependency graph and pgvector-backed semantic search.

## Phase 4 — Orchestration backbone

- Celery workers over Redis; LangGraph state graphs with persistent checkpoints.
- SSE event streaming to the frontend; workflow replay from checkpoints; task lifecycle APIs.

## Phase 5 — Agents and policy gates

- Repository Explorer, Planner, Developer, QA, Security (Semgrep/Gitleaks) and Code Reviewer agents.
- Policy engine for quality gates; bounded retries and timeout budgets; evaluation harness and benchmarks.

## Phase 6 — Delivery and reporting

- Human-approved pull request generation.
- Evidence-backed execution reports, agent performance dashboards (React Flow, Monaco-based diff review).

## Phase 7 — Hardening

- Restricted execution environments for running repository code and tests.
- Audit trails, secret hygiene, CI hardening, load testing, deployment documentation.

Each phase completes only after tests, migrations and documentation for that phase pass and are reviewed. No phase begins before the previous one is approved.
