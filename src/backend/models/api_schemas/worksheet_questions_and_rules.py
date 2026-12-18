from uuid import UUID
from pydantic import ConfigDict, Field
from typing import List, Tuple

from backend.models.api_schemas.base import Base

class Rules(Base):
	number_of_questions: int = Field(default=1, ge=1, le=10)
	topic_overlap: bool = False
	interactivity: bool = False

	# if interactive, these rules apply
	interaction_limit: int = Field(default=3, ge=0, le=5)
	draw_from_previous_questions: bool = False

	model_config = ConfigDict(
		strict=True,
		extra="forbid"
	)

class Topic(Base):
	description: str
	rules: Rules

	model_config = ConfigDict(
		strict=True,
		extra="forbid"
	)

class Resources(Base):
	template_id: UUID | None = None
	external_resources: Tuple[str, ...] | None = None

	model_config = ConfigDict(
		strict=True,
		extra="forbid"
	)

class TopicsWithResources(Base):
	topics: List[Topic]
	resources: Resources

	model_config = ConfigDict(
		strict=True,
		extra="forbid"
	)