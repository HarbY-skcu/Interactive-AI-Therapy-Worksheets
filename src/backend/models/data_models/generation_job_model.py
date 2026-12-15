from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, DateTime, ForeignKey, CheckConstraint, JSON, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.data_models.base_model import Base

class GenerationJob(Base):
	__tablename__ = "generation_jobs"
	__table_args__ = (
		CheckConstraint(
			"status IN ('pending', 'generating', 'completed', 'failed')",
			name = "ck_generation_jobs_status"
		),
	)

	job_id: Mapped[UUID] = mapped_column(
		Uuid(),
		primary_key=True,
		default=uuid4
	)
	user_id: Mapped[UUID] = mapped_column(
		Uuid(),
		ForeignKey("user_information.user_id", ondelete="CASCADE"),
		nullable=False,
		index=True
	)
	status: Mapped[str] = mapped_column(
		String(16),
		nullable=False,
		default="pending"
	)
	prompt_key: Mapped[str] = mapped_column(
		String(255),
		nullable=False
	)
	upload_keys: Mapped[list[str]] = mapped_column(
		JSON(),
		nullable=False,
		default=list
	)
	external_resources: Mapped[list[str]] = mapped_column(
		JSON(),
		nullable=False,
		default=list
	)
	created_at: Mapped[datetime] = mapped_column(
		DateTime(timezone=True),
		nullable=False,
		server_default=func.now()
	)

	user: Mapped["User"] = relationship(
		back_populates="jobs"
	)
