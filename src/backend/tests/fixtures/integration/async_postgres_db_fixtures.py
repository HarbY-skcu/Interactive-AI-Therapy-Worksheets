import asyncio
import uuid

import pytest
import pytest_asyncio
from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from typing import AsyncGenerator

from ..shared.db_containers import postgres_url, clean_db
from backend.domain.Ports.repository import CheckLoginRepository
from backend.infrastructure.repository.async_postgres_db import AsyncPostgresDatabase

@pytest_asyncio.fixture(scope="function")
async def async_database(
	clean_db: None,
	postgres_url: str,
	existing_user: dict
) -> CheckLoginRepository:
	async_db = await asyncio.create_task(AsyncPostgresDatabase.create(postgres_url))
	await async_db.create_new_user(
		**existing_user
	)
	return async_db

@pytest_asyncio.fixture(scope="function")
async def populated_async_database(
	clean_db: None,
	postgres_url: str,
	existing_user: dict
) -> CheckLoginRepository:
	async_db = await asyncio.create_task(AsyncPostgresDatabase.create(postgres_url))
	await asyncio.create_task(async_db.create_new_user(**existing_user))
	return async_db

@pytest_asyncio.fixture(scope="function")
async def disconnected_async_database() -> AsyncGenerator[AsyncPostgresDatabase]:
	engine = create_async_engine(
		"postgresql+asyncpg://nobody:nopass@127.0.0.1:1/nodb",
		poolclass=NullPool,
	)
	db = AsyncPostgresDatabase(
		session_maker=async_sessionmaker(engine, expire_on_commit=False),
		engine=engine,
	)
	yield db
	await engine.dispose()

list_of_invalid_users = [
	{
		'password': "twitterdotC0m@#42",
		'email': "valid_email@gmail.co",
		'user_type': "therapist",
		'user_id': "not valid"
	},
	{
		'password': "twitterdotC0m@#42",
		'email': "invalid_email@gmail?",
		'user_type': "admin",
		'user_id': str(uuid.uuid4())
	}
]

@pytest.fixture
def new_user() -> dict:
	return {
		"password": "newpassw0rd!!@#",
		"email": "randomdood@dahoo.com",
		"user_type": "Therapist",
		"user_id": str(uuid.uuid4()),
	}

@pytest.fixture
def existing_user() -> dict:
	return {
		"password": "123Hello!!@#",
		"email": "tacotuesday@mcsrranked.com",
		"user_type": "Therapist",
		"user_id": str(uuid.uuid4()),
	}