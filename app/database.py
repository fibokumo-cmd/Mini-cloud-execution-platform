import os

from sqlalchemy import create_engine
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
