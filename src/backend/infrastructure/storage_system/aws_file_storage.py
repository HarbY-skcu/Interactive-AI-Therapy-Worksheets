from backend.models.domain_models.storage_item import UploadableStream


class S3FileStorage:
	def __init__(
		self,
		client,
		bucket: str,
	):
		self.client = client
		self.bucket = bucket

	async def store_item(
		self,
		item: UploadableStream,
		item_name: str
	) -> str:
		await self.client.upload_fileobj(
			item,
			self.bucket,
			item_name,
		)
		return item_name

	async def get_item(
		self,
		item_key: str
	) -> bytes:
		response = await self.client.get_object(
			Key=item_key,
			Bucket=self.bucket,
		)
		async with response["Body"] as stream:
			return await stream.read()

	async def delete_item(
		self,
		item_key: str
	) -> None:
		await self.client.delete_object(
			Bucket=self.bucket,
			Key=item_key,
		)

