from sqlalchemy import String, Integer, DateTime, Identity
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.data_models import Base

class WorksheetTemplate(Base):
	__tablename__ = "worksheet_templates"

	template_id: Mapped[int] = mapped_column(
		Identity(start=1, increment=1),
		primary_key=True
	)
	template_link: Mapped[str] = mapped_column(
		String(255),
		nullable=False,
		unique=True
	)