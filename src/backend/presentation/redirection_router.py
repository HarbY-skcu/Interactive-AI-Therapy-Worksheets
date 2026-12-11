import asyncio
import os
from pathlib import Path

import dotenvx
from typing import Annotated

from fastapi import APIRouter, Header, Depends, HTTPException
from starlette import status
from starlette.responses import RedirectResponse

from backend.domain.Ports.repository import CredentialsRepository
from backend.presentation.database_lifespan import get_database, item_lifespan

redirection_router = APIRouter(lifespan=item_lifespan)

async def authorization(
	credential_db: Annotated[CredentialsRepository, Depends(get_database)],
	x_token: Annotated[str, Header()],
) -> bool:
	task = await asyncio.create_task(credential_db.check_for_token(x_token))
	return task

dotenvx.load_dotenv(Path(__file__).parents[1] / "config.env")

@redirection_router.get("/worksheet/new-worksheet")
async def go_to_new_worksheet_creation_page(
	valid_request = Annotated[None, Depends(authorization)],
):
	worksheet_creation_url = os.getenv("WORKSHEET_CREATOR") or ""
	if valid_request:
		return RedirectResponse(
			url = worksheet_creation_url,
			status_code = status.HTTP_302_FOUND,
		)
	else:
		raise HTTPException(
			status_code = status.HTTP_401_UNAUTHORIZED,
			detail="Credentials cannot be validated"
		)

@redirection_router.post("/worksheet")
async def go_to_worksheet_page(
	valid_request = Annotated[None, Depends(authorization)],
):
	worksheet_url = os.getenv("WORKSHEET_URL") or ""
	if valid_request:
		return RedirectResponse(
			url = worksheet_url,
			status_code = status.HTTP_302_FOUND,
		)
	else:
		raise HTTPException(
			status_code = status.HTTP_401_UNAUTHORIZED,
			detail="Credentials cannot be validated"
		)

@redirection_router.post("/clients")
async def go_to_client_menu(
	valid_request = Annotated[None, Depends(authorization)],
):
	clients_url = os.getenv("CLIENTS_URL") or ""
	if valid_request:
		return RedirectResponse(
			url = clients_url,
			status_code = status.HTTP_302_FOUND,
		)
	else:
		raise HTTPException(
			status_code = status.HTTP_401_UNAUTHORIZED,
			detail="Credentials cannot be validated"
		)

@redirection_router.post("/analytics")
async def go_to_analytics_page(
	valid_request = Annotated[None, Depends(authorization)],
):
	analytics_url = os.getenv("ANALYTICS_URL") or ""
	if valid_request:
		return RedirectResponse(
			url = analytics_url,
			status_code = status.HTTP_302_FOUND,
		)
	else:
		raise HTTPException(
			status_code = status.HTTP_401_UNAUTHORIZED,
			detail="Credentials cannot be validated"
		)