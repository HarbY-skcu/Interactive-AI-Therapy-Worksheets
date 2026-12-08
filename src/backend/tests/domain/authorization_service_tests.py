import pytest
import uuid

from backend.domain.service import check_input_service
from backend.domain.service.check_input_service import (
	check_email,
	check_password,
	check_user_type,
	check_token
)

from backend.tests.fixtures.domain.authorization_service_fixtures import(
	valid_tokens,
	invalid_tokens,
	valid_emails,
	invalid_emails,
	valid_passwords,
	invalid_passwords,
	valid_user_types,
	invalid_user_types,
	SECRET_KEY,
	HASHED_PWD_ALGORITHM,
)

@pytest.fixture(autouse=True)
def use_test_signing_key(monkeypatch: pytest.MonkeyPatch):
	# The service reads these at import time, so setting env vars here would be too late
	monkeypatch.setattr(check_input_service, "SECRET_KEY", SECRET_KEY)
	monkeypatch.setattr(check_input_service, "ALGORITHM", HASHED_PWD_ALGORITHM)

@pytest.mark.parametrize(
	"email",
	valid_emails,
)
def test_valid_email_processes_normally(email: str):
	result = check_email(email)
	assert result == email

@pytest.mark.parametrize(
	"invalid_email",
	invalid_emails,
)
def test_invalid_email_raises_error(invalid_email: str):
	with pytest.raises(ValueError):
		check_email(invalid_email)

@pytest.mark.parametrize(
	"invalid_password",
	invalid_passwords,
)
def test_invalid_password_raises_error(invalid_password: str):
	with pytest.raises(ValueError):
		check_password(invalid_password)

@pytest.mark.parametrize(
	"valid_password",
	valid_passwords,
)
def test_valid_password_processes_normally(valid_password: str):
	result = check_password(valid_password)
	assert result == valid_password

@pytest.mark.parametrize(
	"valid_user_type",
	valid_user_types,
)
def test_valid_user_type_processes_without_error(valid_user_type: str):
	result = check_user_type(valid_user_type)
	assert result == valid_user_type

@pytest.mark.parametrize(
	"invalid_user_type",
	invalid_user_types,
)
def test_invalid_user_type_raises_error(invalid_user_type: str):
	with pytest.raises(ValueError):
		check_user_type(invalid_user_type)

@pytest.mark.parametrize(
	'valid_token',
	valid_tokens,
)
def test_valid_token_processes_normally(valid_token: str):
	result = check_token(valid_token)
	assert str(uuid.UUID(str(result), version=4)) == result.lower()

@pytest.mark.parametrize(
	"invalid_token",
	invalid_tokens,
)
def test_invalid_token_raises_error(invalid_token: str):
	with pytest.raises(ValueError):
		check_token(invalid_token)