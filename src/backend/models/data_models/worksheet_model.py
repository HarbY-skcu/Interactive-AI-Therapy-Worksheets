from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, DateTime, Uuid, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.data_models.base_model import Base

class WorksheetPreview(Base):
	__tablename__ = "worksheet_preview"
	__table_args__ = (
		UniqueConstraint("user_id", "worksheet_name", name="uq_worksheet_preview_user_name"),
	)

	worksheet_id: Mapped[UUID] = mapped_column(
		Uuid(),
		comment = "ID of the Worksheet",
		primary_key = True,
		default = uuid4,
	)
	user_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("user_information.user_id", ondelete="CASCADE"),
		comment = "User ID",
		nullable = False,
		index = True,
	)
	worksheet_name: Mapped[str] = mapped_column(
		String(64),
		comment = "Name of the worksheet to display",
		nullable = False,
	)
	date_created: Mapped[datetime] = mapped_column(
		DateTime(),
		comment = "Date the worksheet was created with time in UTC",
		nullable = False,
		server_default = func.now(),
	)
	worksheet_image_preview: Mapped[str] = mapped_column(
		String(255),
		comment = "URL link to the image preview of the worksheet",
		nullable = False,
	)

	user: Mapped["User"] = relationship(
		back_populates="worksheets"
	)
	worksheet_description: Mapped["WorksheetPreviewDescription"] = relationship(
		back_populates="worksheet",
		uselist=False,
		cascade = "all, delete, delete-orphan",
		passive_deletes = True,
	)

class WorksheetPreviewDescription(Base):
	__tablename__ = "worksheet_description"
	worksheet_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("worksheet_preview.worksheet_id", ondelete="CASCADE"),
		comment="ID of the Worksheet",
		primary_key=True,
	)
	worksheet_description: Mapped[str] = mapped_column(
		String(510),
		comment = "Description of the Worksheet",
		nullable = False,
	)

	worksheet: Mapped["WorksheetPreview"] = relationship(
		back_populates="worksheet_description"
	)
