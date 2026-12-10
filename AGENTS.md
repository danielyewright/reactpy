# Codex Workspace Rules

## Stack & Language Conventions
- `web/`: **React + Vite using plain JavaScript (`.js` / `.jsx`)**. Never generate TypeScript (`.ts` / `.tsx`) files, interfaces, or type annotations.
- `api/`: **Python + FastAPI + SQLAlchemy + Alembic** running on PostgreSQL.

## Context & File Reading
- Never scan the full repository. Only inspect files explicitly named or directly imported by the target component/endpoint.
- Treat `web/` and `api/` as separate boundaries unless a task/prompt explicitly spans an API contract.

## Database & Alembic Migrations
- Determine the current database schema strictly from SQLAlchemy models in `api/`, never by reading `api/alembic/versions/`.
- Never run `alembic upgrade head` or `alembic revision --autogenerate` unless explicitly asked in the prompt.
- When generating a migration is requested, run `docker compose exec backend alembic revision --autogenerate -m "<short_slug>"` and inspect only the newly created file in `api/alembic/versions/` before applying it.

## Terminal & Docker Execution
- Never run `docker compose up --build` without `--no-deps` for a single service, and never stream continuous container logs (`docker compose logs -f`).
- Always cap command output to prevent token bloat: append `| tail -n 30` to test runners (`pytest`, `vitest`) and Docker log checks (`docker compose logs --tail=30 <service>`).
- Run targeted tests (e.g., `pytest tests/test_auth.py`) instead of the entire test suite.

## Workflow for Features & Fixes
- For multi-file feature requests, list the exact files in `web/` or `api/` you plan to create or modify in 3–5 bullet points and wait for confirmation before writing code.
- Keep diffs concise; do not rewrite untouched sections of a file.
