from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.data_models import Base

class WorksheetPreview(Base):
	__tablename__ = "worksheet_preview"

	worksheet_id: Mapped[int] = mapped_column(
		Integer(),
		description = "ID of the Worksheet",
		unique = True,
		primary_key = True,
	)
	worksheet_name: Mapped[str] = mapped_column(
		String(64),
		description = "Name of the worksheet to display",
		nullable = False,
		unique = True,
	)
	date_created: Mapped[str] = mapped_column(
		DateTime(),
		description = "Date the worksheet was created with time in UTC",
		nullable = False,
	)
	worksheet_image_preview: Mapped[str] = mapped_column(
		String(255),
		description = "URL link to the image preview of the worksheet",
		nullable = False,
	)

class WorksheetPreviewDescription(Base):
	__tablename__ = "worksheet_description"
	worksheet_id: Mapped[int] = mapped_column(
		Integer(),
		description="ID of the Worksheet",
		nullable = False,
		unique=True,
		primary_key=True,
	)
	worksheet_description: Mapped[str] = mapped_column(
		String(510),
		description = "Description of the Worksheet",
		nullable = False,
	)

