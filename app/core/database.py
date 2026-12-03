
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import BASE_DIR, settings


# Database URL
DATABASE_URL = settings.database_url

database_url = make_url(DATABASE_URL)


# Create database directory for SQLite
if database_url.get_backend_name() == "sqlite":
    if database_url.database and database_url.database != ":memory:":
        BASE_DIR.joinpath("data").mkdir(parents=True, exist_ok=True)


# Database Engine
engine_options = {
    "pool_pre_ping": True,
}

if database_url.get_backend_name() == "sqlite":
    engine_options["connect_args"] = {
        "check_same_thread": False
    }

engine = create_engine(
    DATABASE_URL,
    **engine_options,
)


# Database Session
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# SQLAlchemy Base
class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


# FastAPI Database Dependency
def get_db() -> Generator[Session, None, None]:
    """Provide a database session and close it after use."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
