from backend.models.domain_models.prompt_templates import (
	WORKSHEET_PROMPT,
	WORKSHEET_QUESTION_GENERATION_INSTRUCTIONS,
	TOPIC_AND_RULES,
	TEMPLATE_INSTRUCTIONS,
	SUBMITTED_RESOURCES,
	CLIENT_RESOURCE_REFERENCES,
	GatedPrompt
)
from backend.models.domain_models.worksheet_topics import Topic, WorksheetResources

# Static sections: no context needed, resolve with config=None.
PREAMBLE_RULES: tuple[GatedPrompt[None], ...] = (
	GatedPrompt(WORKSHEET_PROMPT),
	GatedPrompt(WORKSHEET_QUESTION_GENERATION_INSTRUCTIONS),
)

# Resolved once per Topic.
TOPIC_RULES: tuple[GatedPrompt[Topic], ...] = (
	GatedPrompt(
		TOPIC_AND_RULES,
		conditions = lambda c:
		0 < c.rules.number_of_questions <= 10 and
		0 <= c.rules.interaction_limit < 6,
		values = lambda c:
		[{
			"description": c.description,
			"question_count": c.rules.number_of_questions,
			"topic_overlap": c.rules.topic_overlap,
			"interactivity": c.rules.interactivity,
			"interactive_limit": c.rules.interaction_limit,
			"draw_from_previous_questions": c.rules.draw_from_previous_questions,
		}]
	),
)

# Resolved once per worksheet.
RESOURCE_RULES: tuple[GatedPrompt[WorksheetResources], ...] = (
	GatedPrompt(
		TEMPLATE_INSTRUCTIONS,
		conditions = lambda r: bool(r.template_name),
		values = lambda r: [{"template_name": r.template_name}]
	),
	GatedPrompt(
		SUBMITTED_RESOURCES,
		conditions = lambda r: bool(r.resource_files),
		values = lambda r: [{"resource_file_names": "\n".join(r.resource_files)}]
	),
	GatedPrompt(
		CLIENT_RESOURCE_REFERENCES,
		conditions = lambda r: bool(r.client_references),
		values = lambda r: [{"external_resources": "\n".join(r.client_references)}]
	),
)
