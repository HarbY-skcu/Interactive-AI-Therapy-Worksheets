from prompt_templates import (
	WORKSHEET_PROMPT,
	WORKSHEET_QUESTION_GENERATION_INSTRUCTIONS,
	TOPIC_AND_RULES,
	TEMPLATE_INSTRUCTIONS,
	SUBMITTED_RESOURCES,
	CLIENT_RESOURCE_REFERENCES,
	GatedPrompt
)

RULES = {
	"initial": GatedPrompt(
		WORKSHEET_PROMPT
	),
	"question_gen_inst": GatedPrompt(
		WORKSHEET_QUESTION_GENERATION_INSTRUCTIONS,
	),
	"topic_and_rules": GatedPrompt(
		TOPIC_AND_RULES,
		conditions = lambda c:
		0 < c.rules.number_of_questions <= 10 and
		0 <= c.rules.interaction_limit < 6,
		values = lambda c:
		[{
			"description": c.description,
			"question_count": c.rules.number_of_questions,
			"interactivity": c.rules.interactivity,
			"interactive_limit": c.rules.interaction_limit,
			"draw_from_previous_questions": c.rules.draw_from_previous_questions,
		}]
	),
	"template_instructions": GatedPrompt(
		TEMPLATE_INSTRUCTIONS,
		conditions = lambda c:
		c.resource_name,
		values = lambda c:
		[{"template_name": c.resource_name}]
	),
	"question_resources": GatedPrompt(
		SUBMITTED_RESOURCES,
		conditions = lambda c:
		c.resource_files,
		values = lambda c:
		[{
			"resource_file_names": c.resource_files
		}]
	),
	"client_resources": GatedPrompt(
		SUBMITTED_RESOURCES,
		conditions = lambda c:
		c.client_relevant_information,
		values = lambda c:
		[{
			"external_resources": c.client_relevant_information
		}]
	)
}