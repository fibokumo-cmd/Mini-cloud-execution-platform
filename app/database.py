import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


def build_database(database_url: str | None = None):
    url = database_url or os.getenv("DATABASE_URL", "sqlite:///./tasks.db")
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine_options = {"pool_pre_ping": True}
    if url in {"sqlite://", "sqlite:///:memory:"}:
        engine_options["poolclass"] = StaticPool
    engine = create_engine(url, connect_args=connect_args, **engine_options)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return engine, session_factory


def ensure_task_columns(engine) -> None:
    """Add worker lifecycle columns to databases created by the first API version."""
    existing = {column["name"] for column in inspect(engine).get_columns("tasks")}
    additions = {
        "result": "JSON",
        "error": "TEXT",
        "attempts": "INTEGER NOT NULL DEFAULT 0",
        "started_at": "TIMESTAMP",
        "completed_at": "TIMESTAMP",
    }
    with engine.begin() as connection:
        for name, sql_type in additions.items():
            if name not in existing:
                connection.execute(text(f"ALTER TABLE tasks ADD COLUMN {name} {sql_type}"))
