from uuid import UUID

from sqlalchemy import String, Uuid, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.data_models.base_model import Base


class Credentials(Base):
	__tablename__ = 'user_credentials'

	user_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("user_information.user_id", ondelete="CASCADE"),
		nullable = False,
		index = True
	)
	token: Mapped[str] = mapped_column(
		String(512),
		primary_key = True
	)

	user: Mapped["User"] = relationship(
		back_populates = "tokens"
	)
