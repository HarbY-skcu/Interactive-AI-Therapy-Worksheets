from typing import Protocol

from backend.models.domain_models.storage_item import UploadableStream


class ThumbnailRenderer(Protocol):
	def generate_thumbnail(
		self, document_file: UploadableStream
	) -> UploadableStream:
		pass