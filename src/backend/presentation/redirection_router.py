import asyncio
import os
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


@redirection_router.get("/new-worksheet")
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

