from typing import Protocol, runtime_checkable

from backend.models.domain_models.storage_item import UploadableStream


class StorageSystem(Protocol):
	def store_item(self, item: UploadableStream, item_name: str) -> str:
		pass

	def get_item(self, item_url: str) -> UploadableStream:
		pass

