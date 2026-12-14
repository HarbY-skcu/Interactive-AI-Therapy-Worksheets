from dataclasses import dataclass
from typing import Callable
from backend.models.domain_models.worksheet_topics import Rules, Topic


@dataclass(frozen=True)
class PromptSection:
	name: str
	text: str            # may contain {placeholders}
	version: str = "1"   # bump whenever the wording changes

	def render(self, **values: object) -> str:
		return self.text.format(**values).strip()

@dataclass(frozen=True)
class GatedPrompt:
	section: PromptSection
	conditions: Callable[[Topic], bool] = lambda c: True
	values: Callable[[Topic], list[dict]] = lambda c: [{}]

@dataclass(frozen=True)
class ResolvedPrompt:
	name: str
	version: str
	text: str

@dataclass(frozen=True)
class CompletedPrompt:
	text: str
	manifest: tuple[tuple[str, str], ...]

WORKSHEET_PROMPT = PromptSection(
	name="Worksheet Instructions",
	text="""Act as an assistant to a licensed therapist. Your job is to create a list of questions for a worksheet \
that uses resources and context given by a therapist to satisfy a client's specific needs. Strictly follow \
the instructions provided by the therapist. Do not include any personal information within any resources, \
such as the name of the client, direct reference to specific events, or other individuals directly related \
to the client within the questions."""
)


WORKSHEET_QUESTION_GENERATION_INSTRUCTIONS = PromptSection(
	name = "create_topics_for_usage",
	text = """The following are the various topics to write the worksheet questions over. Each topic \
includes a set of worksheet specific rules that the therapist will attach to their digression. These \
rules will apply to questions that make this topic the main focus. If the topic has overlapping themes \
with other topics, match the rules to the topic that best fits the question."""
)

TOPIC_AND_RULES = PromptSection(
	name = "topic_and_rules",
	text = """Topic: {description}
Rules:
number of questions for topic = {question_count}
topic is allowed to overlap with other topics = {topic_overlap}
answers to questions should be interactive = {interactivity}
sub-question interactive limit (only when in interactive mode) = {interactive_limit}
subsequent questions should draw from previous questions = {draw_from_previous_questions}
"""
)

TEMPLATE_INSTRUCTIONS = PromptSection(
	name = "template_instructions",
	text = """Templates are the styling guidance for worksheets. They reflect the questioning style, the formatting \
(text type, the spacing, etc.), and the way questions are asked. Use the file {template_name} as the template for \
the current worksheet."""
)

SUBMITTED_RESOURCES = PromptSection(
	name = "submitted_resources",
	text = """Resources submitted are used as primary sources of information for the formulation of questions. Treat \
their content as sources of truth. If there are minor contradictions, opt for one consistent interpretation. Do not \
include resources embedded within the questions, or acknowledge their existence in any way, like referring to the \
author, the document's title, etc. The resources to be used for the generation of questions are as follows:
{resource_file_names}"""
)

CLIENT_RESOURCE_REFERENCES = PromptSection(
	name = "client_references",
	text = """Client references are resources meant to be shared directly to the client upon them asking for more \
resources and ways to learn about a certain topic. These should only be provided if the client asks for elaboration \
or confusion on a certain topic. For each source, provide a short one sentence summary as to why they are relevant.
External Resources: {external_resources}"""
)