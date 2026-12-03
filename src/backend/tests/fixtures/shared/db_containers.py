import os
from pathlib import Path

import pytest
from typing import Generator

import pytest_asyncio
from alembic import command
from alembic.config import Config
from sqlalchemy import text, NullPool
from sqlalchemy.ext.asyncio import create_async_engine
from testcontainers.community.postgres import PostgresContainer

from backend.models.data_models import Base


@pytest.fixture(scope="session")
def postgres_url() -> Generator[str]:
  with PostgresContainer("postgres:16", driver="asyncpg") as postgres:
    db_url = postgres.get_connection_url()

    backend_dir = Path(__file__).parents[3]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    # alembic/env.py is synchronous and reads DATABASE_URL from the environment
    previous = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = db_url.replace("+asyncpg", "+psycopg")
    try:
      command.upgrade(alembic_cfg, "head")
    finally:
      if previous is None:
        os.environ.pop("DATABASE_URL", None)
      else:
        os.environ["DATABASE_URL"] = previous

    yield db_url

@pytest_asyncio.fixture(scope="function")
async def clean_db(
  postgres_url: str,
):
  yield

  table_names = ", ".join(t.name for t in Base.metadata.sorted_tables)
  if table_names:
    engine = create_async_engine(postgres_url, poolclass=NullPool)
    async with engine.begin() as conn:
      await conn.execute(
        text(f"TRUNCATE TABLE {table_names} RESTART IDENTITY CASCADE;")
      )
    await engine.dispose()