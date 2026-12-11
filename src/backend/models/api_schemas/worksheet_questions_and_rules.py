from pydantic import ConfigDict

from backend.models.api_schemas.base import Base



class Question(Base):
	question_text: str
	rules:

	model_config = ConfigDict(
		strict=True,
		extra="forbid"
	)

class Questions(Base):
