import os
from datetime import timedelta

import pytest


from backend.infrastructure.encrypters.basic_encrypter import BasicJWTEncrypter
from backend.domain.Ports.encrypter import Encrypter

@pytest.fixture
def basic_jwt_encrypter(monkeypatch) -> Encrypter:
	monkeypatch.setenv("SECRET_KEY", "test_secret_key")
	monkeypatch.setenv('HASHED_PWD_ALGORITHM', "HS256")
	monkeypatch.setenv('TOKEN_TTL', "67")
	return BasicJWTEncrypter(
		secret_key = str(os.getenv("SECRET_KEY")),
		hashed_pwd_algorithm = str(os.getenv("HASHED_PWD_ALGORITHM")),
		token_ttl= timedelta(seconds = int(os.getenv("TOKEN_TTL") or 1000))
	)