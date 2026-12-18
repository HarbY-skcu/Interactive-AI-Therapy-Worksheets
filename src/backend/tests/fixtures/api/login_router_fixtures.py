import os
from pathlib import Path

import pytest
import uuid

import pytest_asyncio
from _pytest.monkeypatch import MonkeyPatch
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from backend.presentation.database_lifespan import item_lifespan
from fastapi.testclient import TestClient
from typing import Generator

from sqlalchemy import NullPool, text
from sqlalchemy.ext.asyncio import create_async_engine
from testcontainers.community.postgres import PostgresContainer

from backend.models.data_models import Base
from backend.presentation.login_router import login_router
from backend.presentation.make_account_router import account_maker_router
from backend.presentation.validation_handlers import register_validation_handlers
from backend.tests.fixtures.shared.db_containers import postgres_url, clean_db

@pytest.fixture(scope="function")
def login_router_fixture(
  clean_db: None,
  monkeypatch: MonkeyPatch,
  postgres_url: str,
) -> Generator[TestClient]:
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    monkeypatch.setenv("SECRET_KEY", "test_secret_key")
    monkeypatch.setenv("PWD_ENCRYPTION_ALGORITHM", "HS256")
    test_app = FastAPI(lifespan=item_lifespan)
    register_validation_handlers(test_app)
    test_app.include_router(login_router)
    test_app.include_router(account_maker_router)
    with TestClient(test_app) as app:
      app.post(
        '/account/register',
        json={
          "email": "info@youremail.com",
          "password": "K#7v2bW9",
          "user_type": "Therapist"
        }
      )
      yield app

@pytest.fixture
def login_app_without_db(
  monkeypatch: MonkeyPatch,
  tmp_path: Path,
) -> FastAPI:
  blocker_file = tmp_path / "not_a_dir.txt"
  blocker_file.write_text("I am a file, not a folder.")

  monkeypatch.setenv(
    "DATABASE_URL",
    f"sqlite+aiosqlite:////{blocker_file.resolve()}/db.sqlite"
  )
  monkeypatch.setenv("SECRET_KEY", "test_secret_key")
  monkeypatch.setenv("PWD_ENCRYPTION_ALGORITHM", "HS256")

  test_app = FastAPI(lifespan=item_lifespan)
  register_validation_handlers(test_app)
  test_app.include_router(login_router)
  return test_app

invalid_password_and_emails =   [
  ("", ""),
  ("", "K#7v2bW9"),
  ("info@youremail.com", ""),
  ("info@youremail.com", "wrongpassw0rd*"),
  ("wrong@email.com", "K#7v2bW9"),
  ("wrong@email.com", "wrongpassw0rd*")
]

