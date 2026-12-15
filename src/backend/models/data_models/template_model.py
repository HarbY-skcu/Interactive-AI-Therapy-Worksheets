from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, ForeignKey, Uuid, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.data_models.base_model import Base

class WorksheetTemplate(Base):
	__tablename__ = "worksheet_templates"

	template_id: Mapped[UUID] = mapped_column(
		Uuid(),
		primary_key=True,
		default=uuid4
	)
	template_name: Mapped[str] = mapped_column(
		String(255),
		unique = True,
		nullable = False
	)
	owner_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("user_information.user_id", ondelete="CASCADE"),
		nullable=False,
		index=True
	)
	template_url: Mapped[str] = mapped_column(
		String(255),
		nullable=False,
		unique=True
	)
	thumbnail_url: Mapped[str] = mapped_column(
		String(255),
		nullable=False,
		unique=True
	)
	time_created: Mapped[datetime] = mapped_column(
		DateTime(),
		nullable=False,
		server_default=func.now()
	)

	user: Mapped["User"] = relationship(
		back_populates="templates"
	)
	description: Mapped["TemplateDescription"] = relationship(
		back_populates="templates",
		uselist=False,
		cascade="all, delete, delete-orphan",
		passive_deletes=True
	)

class TemplateDescription(Base):
	__tablename__ = "template_descriptions"
	template_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("worksheet_templates.template_id", ondelete="CASCADE"),
		primary_key=True
	)
	description: Mapped[str] = mapped_column(
		String(510),
		nullable = False
	)

	templates: Mapped["WorksheetTemplate"] = relationship(
		back_populates = "description"
	)
