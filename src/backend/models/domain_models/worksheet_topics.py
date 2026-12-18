from dataclasses import dataclass

@dataclass(frozen=True)
class Rules:
	number_of_questions: int
	topic_overlap: bool
	interactivity: bool
	interaction_limit: int
	draw_from_previous_questions: bool

@dataclass(frozen=True)
class Topic:
	description: str
	rules: Rules

@dataclass(frozen=True)
class WorksheetResources:
	template_name: str | None = None
	resource_files: tuple[str | None, ...] = ()
	client_references: tuple[str | None, ...] = ()

