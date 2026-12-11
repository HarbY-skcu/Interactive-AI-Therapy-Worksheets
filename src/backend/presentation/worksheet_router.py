from datetime import datetime, timezone

from fastapi import APIRouter, UploadFile, Depends
from dotenvx import load_dotenv
from typing import Annotated

from starlette import status

from backend.domain.Ports.storage_system import StorageSystem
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
	"/worksheet/questions",
	status_code = status.HTTP_200_OK,
)
async def submit_new_question(
	file: UploadFile,
)