# Mini Cloud Execution Platform

A learning project focused on building a reliable cloud task-execution platform using Python, FastAPI, SQLAlchemy and distributed-systems principles.

## Goal

Accept controlled tasks through an API, persist their state, execute them with workers, and expose results and logs. Reliability and security are design requirements from the beginning.

## Current milestone: Database-backed worker

The API accepts the allow-listed `echo` task type and stores it as `PENDING`. A separate worker process can claim one pending task, execute it, and persist its result.

Task lifecycle:
`PENDING -> RUNNING -> SUCCEEDED` or `FAILED`.

The worker supports only explicitly allow-listed task handlers. It does not execute arbitrary shell commands or user-supplied code.

## Roadmap

1. **Task API and persistence** — create and retrieve tasks using a durable database.
2. **Task lifecycle** — add worker claims, attempts, and execution state.
3. **Background execution** — introduce a queue and independent continuously running workers.
4. **Recovery and retries** — add leases, stale-task recovery, idempotency, and failure testing.
5. **Controlled runtime** — execute approved operations in an isolated environment.
6. **Observability** — collect structured logs and execution metadata.
7. **Deployment** — deploy and operate the platform.

## Initial technical choices

- Python 3.12+
- FastAPI for the HTTP API
- SQLAlchemy for persistence
- PostgreSQL as the intended deployment database
- SQLite as a lightweight local/test option
- Pytest for automated tests

Redis and Docker are deliberately deferred until earlier milestones justify them.

## Run in Codespaces or locally

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the API:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

OpenAPI documentation is available at `/docs`.

Run one worker pass in a **second terminal**:

```bash
python -m app.worker
```

The worker claims and executes at most one pending task, then exits. Run it again to process another task.

The API uses SQLite by default and creates `tasks.db` in the project directory. Set `DATABASE_URL` to a PostgreSQL connection string when using PostgreSQL.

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
- Use conditional database updates when claiming work.
- Never expose arbitrary code execution in the initial service.
- Add infrastructure only when it solves a demonstrated problem.
