"""A small database-backed worker for the project's allow-listed task types."""

import json
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import sessionmaker

from app.database import Base, build_database, ensure_task_columns
from app.models import Task, TaskStatus


def execute_task(task_type: str, payload: dict) -> dict:
    """Execute one explicitly supported task type; never execute arbitrary code."""
    if task_type == "echo":
        return {"message": payload.get("message", "")}
    raise ValueError(f"Unsupported task type: {task_type}")


def run_once(session_factory: sessionmaker) -> dict | None:
    """Atomically claim and execute at most one pending task."""
    with session_factory() as session:
        task_id = session.scalar(
            select(Task.id)
            .where(Task.status == TaskStatus.PENDING)
            .order_by(Task.created_at, Task.id)
            .limit(1)
        )
        if task_id is None:
            return None

        now = datetime.now(timezone.utc)
        claim = session.execute(
            update(Task)
            .where(Task.id == task_id, Task.status == TaskStatus.PENDING)
            .values(
                status=TaskStatus.RUNNING,
                attempts=Task.attempts + 1,
                started_at=now,
                error=None,
            )
        )
        if claim.rowcount != 1:
            session.rollback()
            return None
        session.commit()

        task = session.get(Task, task_id)
        task_type = task.task_type
        payload = task.payload

    try:
        result = execute_task(task_type, payload)
        final_status = TaskStatus.SUCCEEDED
        error_message = None
    except Exception as exc:
        result = None
        final_status = TaskStatus.FAILED
        error_message = f"{type(exc).__name__}: {exc}"

    with session_factory() as session:
        task = session.get(Task, task_id)
        task.status = final_status
        task.result = result
        task.error = error_message
        task.completed_at = datetime.now(timezone.utc)
        session.commit()
        return {
            "id": task.id,
            "status": task.status,
            "result": task.result,
            "error": task.error,
            "attempts": task.attempts,
        }


def main() -> None:
    engine, session_factory = build_database()
    Base.metadata.create_all(bind=engine)
    ensure_task_columns(engine)
    outcome = run_once(session_factory)
    print(json.dumps(outcome or {"message": "No pending tasks"}, default=str))


if __name__ == "__main__":
    main()
