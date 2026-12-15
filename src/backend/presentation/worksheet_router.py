import asyncio
import json
from datetime import datetime, timezone

import uuid
from fastapi import APIRouter, UploadFile, Depends, Form, HTTPException, File
from dotenvx import load_dotenv
from typing import Annotated, List

from pydantic import ValidationError
from sqlalchemy.sql.functions import user
from starlette import status

from backend.domain.Ports.storage_system import StorageSystem
from backend.domain.service.prompt_creator import PromptBuilder
from backend.models.api_schemas.worksheet_questions_and_rules import TopicsWithResources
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

# outputs the user id of the token recieved at the end point
def authentication() -> str:
	...

def create_prompt_builder() -> PromptBuilder:
	...

def parse_topics(
	payload: Annotated[str, Form()]
)-> TopicsWithResources:
	try:
			return TopicsWithResources.model_validate_json(payload)
	except ValidationError as e:
			raise HTTPException(status_code=422, detail=json.loads(e.json()))

@worksheet_router.post(
	"/new-template",
	status_code = status.HTTP_201_CREATED,
)
async def submit_new_template(
	user_id: Annotated[None, Depends(authentication)],
	file: UploadFile,
	file_storage: Annotated[StorageSystem, Depends(connect_to_storage_system)],
	db: Annotated[None, Depends(connect_to_database)],
	thumbnail_renderer: Annotated[None, Depends(create_image_renderer)],
):
	new_item_url = await asyncio.create_task(file_storage.store_item(file.file, file.filename))
	thumbnail = thumbnail_renderer.generate_thumbnail(file.file)
	new_thumbnail_url = await asyncio.create_task(file_storage.store_item(thumbnail, file.filename + ".jpg"))

	template_id = uuid.uuid4()
	new_template = Template(
		template_id = template_id,
		template_name = file.filename,
		template_url = new_item_url,
		owner_id = user_id,
		thumbnail_url = new_thumbnail_url,
		time_created = datetime.now(tz=timezone.utc),
	)
	await db.add_new_template(new_template)
	if new_template.description:
		await db.add_new_description(
			new_template.template_id,
			new_template.template_name,
			new_template.description
		)

	return {
		"result": "Template created successfully",
	}

@worksheet_router.post(
	"/topics",
	status_code = status.HTTP_201_CREATED,
)
async def submit_topics_with_resources(
	topics_with_resources: Annotated[TopicsWithResources, Depends(parse_topics)],
	file_storage: Annotated[StorageSystem, Depends(connect_to_storage_system)],
	db: Annotated[None, Depends(connect_to_database)],
	prompt_creator: Annotated[PromptBuilder, Depends(create_prompt_builder)],
	reference_documents: Annotated[List[UploadFile] | None, File()] = None,
):
	if reference_documents is None:
		reference_documents_names = []
	else:
		reference_documents_names = [doc.filename for doc in reference_documents]


	job_id = uuid.uuid4()

	topic_list = convert_topics_to_list(topics_with_resources.topics) # service
	resources = format_resources(
		topics_with_resources.resources,
		reference_documents_names
	) # service

	topic_prompts = configure_topic_prompts(topic_list) # service
	resource_prompts = configure_resource_prompts(resources) # service

	resolved_prompts = resolve_gated_prompts(topic_prompts + resource_prompts) # service
	complete_prompt = prompt_creator.build(resolved_prompts)

	prompt_key = f"jobs/{job_id}/prompt.txt"
	prompt_file = make_prompt_into_file(complete_prompt) # service
	await asyncio.create_task(file_storage.store_item(prompt_file, prompt_key))

	file_keys = list()
	for item in reference_documents:
		file_key = f"jobs/{job_id}/reference_documents/{item.filename}"
		file_keys.append(file_key)
		await asyncio.create_task(file_storage.store_item(item.file, file_key))

	await asyncio.create_task(
		db.create_new_job(
			job_id = job_id,
			user_id = user.id,
			prompt_key = prompt_key,
			upload_keys = file_keys,
			external_resources = resources.external_resources,
			created_at = datetime.now(tz=timezone.utc),
		)
	)

	return {
		"job_id": job_id,
	}
