from sqlalchemy.orm import Mapped, mapped_column

from backend.models.data_models import Base


class Credentials(Base):
	__tablename__ = 'user_credentials'

	user_id: Mapped[str] = mapped_column(nullable = False)
	token: Mapped[str] = mapped_column(
		primary_key = True,
		nullable = False,
		unique = True
	)