from typing import Sequence, List

from backend.models.domain_models.prompt_templates import GatedPrompt, ResolvedPrompt, CompletedPrompt, T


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

