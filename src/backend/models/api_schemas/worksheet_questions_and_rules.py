from fastapi import UploadFile
from pydantic import ConfigDict
from typing import List

from backend.models.api_schemas.base import Base

class Rules(Base):
	number_of_questions: int = 1
	topic_overlap: bool = False
	interactivity: bool = False

	# if interactive, these rules apply
	interaction_limit: int = 3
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
	templates: List[UploadFile] | None = None
	external_resources: List[str] | None = None
	reference_resources: List[UploadFile] | None = None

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