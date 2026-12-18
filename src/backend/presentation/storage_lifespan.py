import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict

import aioboto3
from fastapi import FastAPI, Request

from backend.domain.Ports.storage_system import StorageSystem
from backend.infrastructure.storage_system.aws_file_storage import S3FileStorage


@asynccontextmanager
async def storage_lifespan(
  app: FastAPI,
) -> AsyncGenerator[Dict[str, object], None]:
  """Open one S3 client for the app's lifetime and expose it via state.

  Fails fast if the bucket is not configured.
  """
  bucket = os.getenv("S3_BUCKET_NAME")
  if not bucket:
    raise ValueError("S3_BUCKET_NAME environment variable not set")
  session = aioboto3.Session()
  async with session.client("s3", region_name=os.getenv("AWS_REGION")) as client:
    yield {"s3_client": client, "s3_bucket": bucket}


def connect_to_storage_system(request: Request) -> StorageSystem:
  return S3FileStorage(request.state.s3_client, request.state.s3_bucket)
