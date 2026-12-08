import datetime

import jwt
import uuid
import pytest

valid_emails = [
	'email@example.com',
	'firstname.lastname@example.com',
	'email@subdomain.example.com',
	'firstname+lastname@example.com',
	'email@123.123.123.123',
	'email@[123.123.123.123]',
	'“email”@example.com',
	'1234567890@example.com',
	'email@example-one.com',
	'_______@example.com',
	'email@example.name',
	'email@example.museum',
	'email@example.co.jp',
	'firstname-lastname@example.com',
]

invalid_emails = [
	'plainaddress',
	'#@%^%#$@#$@#.com',
	'@example.com',
	'Joe Smith <email@example.com>',
	'email.example.com',
	'email@example@example.com',
	'.email@example.com',
	'email.@example.com',
	'email..email@example.com',
	'あいうえお@example.com',
	'email@example.com (Joe Smith)',
	'email@example',
	'email@-example.com',
	'email@example.web',
	'email@111.222.333.44444',
	'email@example..com',
	'Abc..123@example.com',
]

valid_user_types = [
	'client',
	'therapist',
	'admin'
]

invalid_user_types = [
	'Patient',
	'Counselor',
	'Doctor',
	'administrator'
]

valid_passwords = [
	'Passw0rd!',
	'A1@bcdef',
	'1234567A$',
	'ABCDEFG1#',
	'aB1!aB1!',
	'Z9&zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz'
	'zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz'
]

invalid_passwords = [
	'""',
	'Ab1!',
	'Abcdef1',
	'passw0rd!',
	'Password!',
	'Passw0rd',
	'Passw0rd_',
	'Pass w0rd!',
	'Passw0rd!🔑',
	'A1@bcdefghijklmnopqrstuvwxyzABCDEF'
	'GHIJKLMNOPQRSTUVWXYZ1234567890@$!%*?&#A',
]

HASHED_PWD_ALGORITHM = "HS256"
SECRET_KEY = "test_secret_key_for_hs256_signing_only"
valid_tokens = [
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "therapist",
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
		},
		SECRET_KEY,
	),
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "client",
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=24),
		},
		SECRET_KEY,
		algorithm = HASHED_PWD_ALGORITHM
	)
]

invalid_tokens = [
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "admin",
			"exp": datetime.datetime.now(datetime.UTC),
		},
		SECRET_KEY,
		algorithm = HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "therapist",
			"expiration": int((datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1)).timestamp()),
		},
		SECRET_KEY,
		algorithm = HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "therapist",
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
			"another_bit_of_random_info": "hi"
		},
		SECRET_KEY,
		algorithm = HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_type": "therapist",
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
		},
		SECRET_KEY,
		algorithm=HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"user_type": "therapist",
		},
		SECRET_KEY,
		algorithm=HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_type": "therapist",
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
		},
		SECRET_KEY,
		algorithm=HASHED_PWD_ALGORITHM
	),
	jwt.encode(
		{
			"user_id": str(uuid.uuid4()),
			"exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=1),
		},
		SECRET_KEY,
		algorithm=HASHED_PWD_ALGORITHM
	)
]