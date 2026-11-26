"""Database engine and session handling (SQLAlchemy 2.0).

Database-per-service: this service owns the `notifications_db` database. No other
service reads its tables directly; they call this service's API instead.
"""
import re
import zlib

from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
# pool_pre_ping drops dead connections after an RDS failover or restart.
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_schema() -> None:
    """Create tables exactly once, even when several processes start together.

    Each container runs two uvicorn workers and ECS starts several tasks at
    once. On an empty database they all ran CREATE TABLE concurrently and one
    crashed (UniqueViolation, Jenkins build #2). A transaction-scoped
    PostgreSQL advisory lock serialises schema creation across all of them.
    """
    if engine.dialect.name != "postgresql":
        Base.metadata.create_all(bind=engine)
        return
    ensure_database()
    lock_id = zlib.crc32(engine.url.database.encode())  # one lock per service database
    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(:id)"), {"id": lock_id})
        Base.metadata.create_all(bind=conn)


def ensure_database() -> None:
    """Create this service's database on first start (e.g. a brand-new RDS instance).

    Connects to the always-present `postgres` maintenance database. If several
    workers or ECS tasks race, the losers get "already exists", which is fine.
    Trade-off: the database user needs CREATEDB; a stricter setup would create
    databases and per-service users from an administrative pipeline step.
    """
    name = engine.url.database
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", name or ""):
        raise ValueError(f"unsafe database name: {name!r}")
    admin = create_engine(engine.url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            exists = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = :d"), {"d": name}).scalar()
            if not exists:
                try:
                    conn.execute(text(f'CREATE DATABASE "{name}"'))  # name validated above
                except DBAPIError as exc:
                    if "already exists" not in str(exc):
                        raise
    finally:
        admin.dispose()
