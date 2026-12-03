import pytest
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from backend.domain.Ports.repository import CheckLoginRepository
from backend.models.domain_models.user_identity import UserInformation
from backend.tests.fixtures.integration.async_postgres_db_fixtures import async_database, list_of_invalid_users

class TestAsyncPostgresDb:

  @pytest.mark.asyncio
  async def test_if_db_is_connected(
    self,
    async_database: CheckLoginRepository
  ):
    try:
      async with async_database.engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        assert result.scalar() == 1
    except OperationalError as e:
        pytest.fail(f"Database connection failed: {e}")

  @pytest.mark.asyncio
  async def test_if_db_not_connected(
    self,
    disconnected_async_database: CheckLoginRepository
  ):
    with pytest.raises((OperationalError, OSError)):
      async with disconnected_async_database.engine.connect() as conn:
        await conn.execute(text("SELECT 1"))

  @pytest.mark.asyncio
  async def test_if_new_user_is_created(
    self,
    async_database: CheckLoginRepository,
    new_user: dict
  ):
    await async_database.create_new_user(
      **new_user
    )

    result = await async_database.fetch_user(
      email = new_user["email"],
    )

    assert result == UserInformation(
      password = new_user["password"],
      email = new_user["email"],
      user_type = new_user["user_type"].lower(),
      user_id = new_user["user_id"],
    )


  @pytest.mark.asyncio
  @pytest.mark.parametrize(
    "potential_user",
    list_of_invalid_users
  )
  async def test_if_invalid_users_are_denied(
    self,
    async_database: CheckLoginRepository,
    potential_user: dict,
  ):
    with pytest.raises(ValueError):
      await async_database.create_new_user(**potential_user)

  @pytest.mark.asyncio
  async def test_result_when_user_exists(
    self,
    populated_async_database: CheckLoginRepository,
    existing_user: dict
  ):
    result = await populated_async_database.check_if_credentials_are_allowed(email=existing_user["email"])
    assert result is False

  @pytest.mark.asyncio
  async def test_result_when_user_does_not_exist(
    self,
    populated_async_database: CheckLoginRepository,
    new_user: dict
  ):
    result = await populated_async_database.check_if_credentials_are_allowed(email=new_user["email"])
    assert result is True
