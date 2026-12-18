from typing import Sequence, List, Tuple

from backend.models.domain_models.prompt_templates import GatedPrompt, ResolvedPrompt, CompletedPrompt, T
from backend.models.api_schemas.worksheet_questions_and_rules import Rules as APIRules, Topic as APITopic, Resources as APIResources
from backend.models.domain_models.worksheet_topics import Rules as SystemRules, Topic as SystemTopic, WorksheetResources
from backend.models.domain_models.conditional_prompts import PREAMBLE_RULES, TOPIC_RULES, RESOURCE_RULES

def resolve_gated_prompts(
	config: T,
	gates: Sequence[GatedPrompt[T]]
) -> List[ResolvedPrompt]:
	resolved = list()
	for gate in gates:
		if not gate.conditions(config):
			continue
		for values in gate.values(config):
			resolved.append(
				ResolvedPrompt(
					name = gate.section.name,
					version = gate.section.version,
					text = gate.section.render(**values)
				)
			)
	return resolved

def resolve_worksheet_prompts(
	topics: Sequence[SystemTopic],
	resources: WorksheetResources,
) -> List[ResolvedPrompt]:
	"""Pair each rule set with the config it gates on, in final prompt order."""
	resolved = resolve_gated_prompts(None, PREAMBLE_RULES)
	for topic in topics:  # TOPIC_RULES run once per topic
		resolved += resolve_gated_prompts(topic, TOPIC_RULES)
	resolved += resolve_gated_prompts(resources, RESOURCE_RULES)
	return resolved

class PromptBuilder:
	def __init__(self, separator: str = "\n\n", max_chars: int | None = None):
		self.separator = separator
		self.max_chars = max_chars

	def build(self, pieces: list[ResolvedPrompt]) -> CompletedPrompt:
		text = self.separator.join(piece.text for piece in pieces)
		if self.max_chars is not None and len(text) > self.max_chars:
				raise ValueError(f"prompt is {len(text)} chars, over the {self.max_chars} limit")
		return CompletedPrompt(
			text = text,
			manifest = tuple(
				(p.name, p.version)
				for p in pieces
			)
		)

def _map_to_rules(
	api_rule: APIRules,
) -> SystemRules:
	return SystemRules(
		api_rule.number_of_questions,
		api_rule.topic_overlap,
		api_rule.interactivity,
		api_rule.interaction_limit,
		api_rule.draw_from_previous_questions,
	)

def map_to_topics(
	api_topic: APITopic,
) -> SystemTopic:
	return SystemTopic(
		description=api_topic.description,
		rules=_map_to_rules(api_topic.rules)
	)

def map_to_resources(
	api_resources: APIResources,
	list_of_resource_files: Tuple[str | None, ...],
	template_name: str | None = None,
) -> WorksheetResources:
	return WorksheetResources(
		template_name = template_name,
		resource_files = list_of_resource_files,
		client_references = api_resources.external_resources or ()
	)

