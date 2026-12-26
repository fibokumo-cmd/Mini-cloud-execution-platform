# Mini Cloud Execution Platform

A learning project focused on building a reliable cloud task-execution platform using Python, FastAPI, PostgreSQL and distributed-systems principles.

## Goal

Accept controlled tasks through an API, persist their state, execute them with workers, and expose results and logs. Reliability and security are design requirements from the beginning.

## Current milestone: Task API

The first implementation provides:
- A health endpoint.
- Task submission with a deliberately restricted task type (`echo`).
- Durable task records using SQLAlchemy.
- Task retrieval by ID.
- SQLite by default for local development; PostgreSQL through `DATABASE_URL`.
- Automated API tests.

This version stores tasks as `PENDING`. It does not execute them yet.

## Roadmap

1. **Task API and persistence** — create and retrieve tasks using a durable database.
2. **Task lifecycle** — add worker claims, leases, attempts, and safe retry behavior.
3. **Background execution** — introduce a queue and independent workers.
4. **Controlled runtime** — execute an allow-listed set of operations in an isolated environment.
5. **Observability** — collect structured logs and execution metadata.
6. **Reliability and security** — add limits, timeouts, idempotency, and failure testing.
7. **Deployment** — deploy and operate the platform.

## Initial technical choices

- Python 3.12+
- FastAPI for the HTTP API
- SQLAlchemy for persistence
- PostgreSQL as the deployment database
- SQLite as a lightweight local/test option
- Pytest for automated tests

Redis, Docker, and Railway deployment are deliberately deferred until earlier milestones justify them.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API uses SQLite by default and creates `tasks.db` in the project directory. Set `DATABASE_URL` to a PostgreSQL connection string when using PostgreSQL.

OpenAPI documentation is available at `/docs`.

## Run tests

```bash
pytest -q
```

## API examples

Create a task:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"task_type":"echo","payload":{"message":"hello"}}'
```

Retrieve a task using the returned ID:

```bash
curl http://127.0.0.1:8000/tasks/TASK_ID
```

Health check: `GET /health`.

## Engineering principles

- Persist task state before acknowledging submission.
- Treat the database as the source of truth.
- Assume workers can crash at any point.
- Design retries around idempotent effects.
- Never expose arbitrary code execution in the initial service.
- Add infrastructure only when it solves a demonstrated problem.
