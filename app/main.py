from collections.abc import Generator

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app.database import Base, build_database, ensure_task_columns
from app.models import Task
from app.schemas import TaskCreate, TaskRead


def create_app(database_url: str | None = None) -> FastAPI:
    engine, session_factory = build_database(database_url)
    Base.metadata.create_all(bind=engine)
    ensure_task_columns(engine)

    app = FastAPI(
        title="Mini Cloud Execution Platform",
        description="A small, durable API for submitting controlled execution tasks.",
        version="0.2.0",
    )
    app.state.engine = engine
    app.state.session_factory = session_factory

    def get_session() -> Generator[Session, None, None]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
    def create_task(body: TaskCreate, session: Session = Depends(get_session)):
        task = Task(task_type=body.task_type, payload=body.payload)
        session.add(task)
        session.commit()
        session.refresh(task)
        return task

    @app.get("/tasks/{task_id}", response_model=TaskRead)
    def get_task(task_id: str, session: Session = Depends(get_session)):
        task = session.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    return app


app = create_app()
