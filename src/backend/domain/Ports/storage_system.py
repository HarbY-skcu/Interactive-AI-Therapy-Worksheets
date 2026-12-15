from typing import Protocol, runtime_checkable

from backend.models.domain_models.storage_item import UploadableStream


class StorageSystem(Protocol):
	async def store_item(self, item: UploadableStream, item_name: str) -> str:
		pass

	async def get_item(self, item_key: str) -> UploadableStream:
		pass

	async def delete_item(self, item_key: str) -> None:
		pass

