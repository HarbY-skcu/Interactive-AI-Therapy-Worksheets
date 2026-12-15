from typing import Sequence, List

from backend.models.domain_models.prompt_templates import GatedPrompt, ResolvedPrompt, CompletedPrompt, T
from backend.models.api_schemas.worksheet_questions_and_rules import Topic
from backend.models.domain_models.worksheet_topics import WorksheetResources, Topic as TopicData, Rules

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


def convert_topics_to_list(
	topics: List[Topic]
) -> List[TopicData]:
	list_of_topics = list()
	for topic in topics:
		rule = Rules(
			number_of_questions = topic.rules.number_of_questions,
			topic_overlap = topic.rules.topic_overlap,
			interactivity =topic.rules.interactivity,
			interaction_limit =topic.rules.interaction_limit,
			draw_from_previous_questions = topic.rules.draw_from_previous_questions
		)
		list_of_topics.append(
			TopicData(
				description = topic.description,
				rules = rule
			)
		)
	return list_of_topics

def format_resources(

)