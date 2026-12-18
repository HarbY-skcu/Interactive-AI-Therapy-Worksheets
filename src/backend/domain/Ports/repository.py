from typing import Protocol

from sqlalchemy.ext.asyncio import AsyncEngine

from backend.models.domain_models.storage_item import Template, TemplateDescription
from backend.models.domain_models.user_identity import UserInformation

class CheckLoginRepository(Protocol):

  @classmethod
  async def create(
    cls,
    db_url: str,
    engine: AsyncEngine | None = None
  ):
    pass

  async def check_if_credentials_are_allowed(
    self,
    email: str,
  ) -> bool:
    pass

  async def create_new_user(
    self,
    password: str,
    email: str,
    user_type: str,
    user_id: str
  ) -> None:
    pass

  async def fetch_user(
    self,
    email: str,
  ) -> UserInformation | None:
    pass

  async def set_credentials(
    self,
    token: str,
    user_id: str
  ) -> None:
    pass

class CredentialsRepository(Protocol):
  async def check_for_token(
    self,
    token: str,
  ) -> bool:
    pass

class TemplateRepository(Protocol):
  async def add_new_template(
    self,
    template: Template
  ) -> None:
    ...

  async def fetch_template(
    self,
    template_id: str,
  ) -> Template:
    ...

  async def add_new_template_description(
    self,
    template_id: str,
    template_name: str,
    description: str,
  ) -> None:
    ...

  async def fetch_template_description(
    self,
    template_id: str,
  ) -> TemplateDescription:
    ...