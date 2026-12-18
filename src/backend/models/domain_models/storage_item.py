from dataclasses import dataclass
from datetime import datetime
from types import TracebackType
from typing import runtime_checkable, Protocol, Self


@runtime_checkable
class UploadableStream(Protocol):
	def read(self, size: int = -1, /) -> bytes:
		...


@dataclass(frozen=True)
class Item:
	item_name: str | None
	item_url: str
	time_created: datetime

@dataclass(frozen=True)
class Template(Item):
	template_id: str
	template_name: str
	template_url: str
	owner_id: str
	time_created: datetime
	thumbnail_url: str
	description: str | None = None

@dataclass(frozen=True)
class TemplateDescription(Item):
	template_id: str
	template_name: str
	template_description: str