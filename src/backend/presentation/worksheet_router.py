import json
from datetime import datetime, timezone

from fastapi import APIRouter, UploadFile, Depends, Form, HTTPException, File
from dotenvx import load_dotenv
from typing import Annotated, List

from pydantic import ValidationError
from starlette import status

from backend.domain.Ports.storage_system import StorageSystem
from backend.models.api_schemas.worksheet_questions_and_rules import Topics
from backend.models.domain_models.storage_item import Template

worksheet_router = APIRouter(
	prefix = "/worksheet",
)

load_dotenv("../config.env")

def connect_to_storage_system() -> StorageSystem:
	...

def connect_to_database():
	...

def create_image_renderer():
	...

def parse_topics(
	topics: Annotated[str, Form()]
)-> Topics:
	try:
			return Topics.model_validate_json(topics)
	except ValidationError as e:
			raise HTTPException(status_code=422, detail=json.loads(e.json()))

@worksheet_router.post(
	"/worksheet/new-template",
	status_code = status.HTTP_201_CREATED,
)
async def submit_new_template(
	file: UploadFile,
	file_storage: Annotated[None, Depends(connect_to_storage_system)],
	db: Annotated[None, Depends(connect_to_database)],
	thumbnail_renderer: Annotated[None, Depends(create_image_renderer)],
):
	new_item_url = file_storage.store_item(file.file, file.filename)
	thumbnail = thumbnail_renderer.generate_thumbnail(file.file)
	new_thumbnail_url = file_storage.store_item(thumbnail, file.filename + ".jpg")

	new_item = Template(
		item_name = file.filename,
		item_url = new_item_url,
		thumbnail_url = new_thumbnail_url,
		time_created = datetime.now(tz=timezone.utc),
	)
	db.add_new_template(new_item)
	if new_item.description:
		db.add_new_description(
			new_item.item_name,
			new_item.description
		)

	return {
		"result": "Template created successfully",
	}

@worksheet_router.post(
	"/worksheet/topics",
	status_code = status.HTTP_200_OK,
)
async def submit_topics(
	topics: Annotated[Topics, Depends(parse_topics)],
	session_notes: Annotated[List[UploadFile] | None, File()] = None,
	reference_documents: Annotated[List[UploadFile] | None, File()] = None,
	prompt_creator: Annotated[] = None,
):
	if session_notes is None:
		session_notes = []
	if reference_documents is None:
		reference_documents = []

	list_of_topics = topics.topics

	# service: create prompt from each topic, and their respective rules
