import asyncio
import json
from datetime import datetime, timezone

import uuid
from fastapi import APIRouter, UploadFile, Depends, Form, HTTPException, File
from dotenvx import load_dotenv
from typing import Annotated, List

from pydantic import ValidationError
from starlette import status

from backend.domain.service.text_to_file_service import turn_prompt_into_file
from backend.domain.Ports.storage_system import StorageSystem
from backend.domain.service.prompt_creator_service import PromptBuilder, map_to_topics, map_to_resources, \
	resolve_worksheet_prompts
from backend.models.api_schemas.worksheet_questions_and_rules import TopicsWithResources
from backend.models.domain_models.storage_item import Template
from backend.presentation.storage_lifespan import connect_to_storage_system

worksheet_router = APIRouter(
	prefix = "/worksheet",
)

load_dotenv("../config.env")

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
		await db.add_new_template_description(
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
	user_id: Annotated[str, Depends(authentication)],
	reference_documents: Annotated[List[UploadFile] | None, File()] = None,
):
	reference_documents = reference_documents or []
	reference_documents_names = [doc.filename for doc in reference_documents]


	job_id = uuid.uuid4()

	topic_list = list()
	for topic in topics_with_resources.topics:
		topic_list.append(
			map_to_topics(topic)
		)
	template_id = topics_with_resources.resources.template_id
	template_name = await db.get_template_name(str(template_id)) if template_id else None
	resources = map_to_resources(
		topics_with_resources.resources,
		tuple(reference_documents_names),
		template_name,
	)

	resolved_prompts = resolve_worksheet_prompts(topic_list, resources) # service
	completed_prompt = prompt_creator.build(resolved_prompts)

	prompt_key = f"jobs/{job_id}/prompt.txt"
	with turn_prompt_into_file(completed_prompt) as prompt_file: # service
		await asyncio.create_task(file_storage.store_item(prompt_file, prompt_key))

	file_keys = list()
	for item in reference_documents:
		file_key = f"jobs/{job_id}/reference_documents/{item.filename}"
		await asyncio.create_task(file_storage.store_item(item.file, file_key))
		file_keys.append(file_key)

	await asyncio.create_task(
		db.create_new_job(
			job_id = job_id,
			user_id = user_id,
			prompt_key = prompt_key,
			upload_keys = file_keys,
			external_resources = resources.client_references,
			created_at = datetime.now(tz=timezone.utc),
		)
	)

	return {
		"job_id": job_id,
	}
