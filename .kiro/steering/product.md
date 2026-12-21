# RepoPilot steering

## Product
RepoPilot: self-hostable, policy-driven autonomous AI software engineering platform. It connects to GitHub repositories, investigates issues, produces code fixes, runs tests, performs security review, and opens human-approved pull requests. Transparency and human control are core, not features.

## Stack rules
- Backend: Python only. FastAPI, Pydantic, SQLAlchemy (async), Alembic, PostgreSQL (+pgvector), Redis, Celery. LangGraph + Gemini later for agents.
- Frontend: React + TypeScript + Vite + Tailwind + shadcn/ui; React Flow and Monaco for workflow/diff views later.
- Never introduce Java, Spring, Express.js, MongoDB, Kafka, Kubernetes or extra microservices.

## Architecture rules
- Modular monolith: one FastAPI app plus Celery workers. PostgreSQL is the single source of truth; Redis is broker/events.
- API routes are namespaced under `/api/v1` and stay thin; business logic lives in domain service modules.
- Schema changes happen only through Alembic migrations; never create tables ad hoc.
- Repository code executes only inside restricted sandbox environments, never on the host.

## Coding conventions
- Type-annotated Python (3.12+ target); `ruff check backend` must pass before commits.
- Strict TypeScript; `npm run build` in `frontend/` must pass.
- Configuration comes from environment variables via Pydantic Settings (prefix `REPOPILOT_`), frontend via `VITE_`. No hardcoded credentials or URLs.
- Structured JSON logging via `app.core.logging`; no print statements.
- Errors flow through `app.core.errors` handlers; expected failures raise `AppError` subclasses.

## Honesty rules
- Never fabricate execution results, tool outputs or test outcomes. Report skipped or failing checks explicitly.
- Every agent action must be traceable to persisted evidence in a later phase.

## Process rules
- Phase-by-phase delivery; do not start the next phase without user approval.
- Keep dependencies minimal for the current phase only.
