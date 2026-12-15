from uuid import UUID as PyUUID

from sqlalchemy import CheckConstraint, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from typing import List

from .base_model import Base
from backend.domain.service.check_input_service import (
  check_password,
  check_email,
  check_user_type,
  check_token,
  check_user_id
)

# Child models are registered in backend.models.data_models.__init__;
# relationships reference them by string name to avoid circular imports.

class User(Base):
  __tablename__ = 'user_information'
  __table_args__ = (
    CheckConstraint(
      "user_type IN ('client', 'therapist', 'admin')",
      name = "ck_user_information_user_type"
    ),
  )

  password: Mapped[str] = mapped_column(
    String(255),
    nullable=False,
  )
  email: Mapped[str] = mapped_column(
    String(255),
    unique = True,
    nullable = False,
  )
  user_type: Mapped[str] = mapped_column(
    String(16),
    nullable = False,
  )
  user_id: Mapped[PyUUID] = mapped_column(
    Uuid(),
    primary_key=True,
  )

  jobs: Mapped[List["GenerationJob"]] = relationship(
    back_populates = "user",
    cascade = "all, delete, delete-orphan",
    passive_deletes = True
  )
  templates: Mapped[List["WorksheetTemplate"]] = relationship(
    back_populates = "user",
    cascade = "all, delete, delete-orphan",
    passive_deletes = True
  )
  tokens: Mapped[List["Credentials"]] = relationship(
    back_populates = "user",
    cascade = "all, delete, delete-orphan",
    passive_deletes = True
  )
  worksheets: Mapped[List["WorksheetPreview"]] = relationship(
    back_populates = "user",
    cascade = "all, delete, delete-orphan",
    passive_deletes = True
  )

  @validates("user_type")
  def validate_type(self, _, user_type: str) -> str:
    return check_user_type(user_type)

  @validates("email")
  def validate_email(self, _, email: str) -> str:
    return check_email(email)

  @validates("user_id")
  def validate_user_id(self, _, user_id) -> PyUUID:
    return PyUUID(check_user_id(str(user_id)))

  def __repr__(self):
    return f"<User_id {self.user_id}, email: {self.email}>"