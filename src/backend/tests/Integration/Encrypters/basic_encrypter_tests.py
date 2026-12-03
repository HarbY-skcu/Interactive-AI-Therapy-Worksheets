import os

import bcrypt
import jwt
import pytest
import uuid

from backend.domain.Ports.encrypter import Encrypter
from backend.tests.fixtures.integration.basic_encrypter_fixtures import basic_jwt_encrypter

def test_password_is_encrypted(
	basic_jwt_encrypter: Encrypter,
):
	encryption_result = basic_jwt_encrypter.encrypt_password(pwd="X14ngW1llB3W1f3<3")
	pwd = encryption_result.hashed_password

	assert bcrypt.checkpw(b"X14ngW1llB3W1f3<3", pwd)

def test_tokens_are_encrypted(
	basic_jwt_encrypter: Encrypter,
):
	unique_user_id = uuid.uuid4()
	user_type = "client"

	my_token = basic_jwt_encrypter.make_encrypted_token(
		user_id = str(unique_user_id),
		user_type = user_type
	)

	result = jwt.decode(my_token, key = str(os.getenv("SECRET_KEY")), algorithms="HS256")
	assert result["user_id"] == str(unique_user_id)
	assert result["user_type"] == user_type
