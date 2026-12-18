from tempfile import TemporaryFile, SpooledTemporaryFile
from typing import IO, BinaryIO

from backend.models.domain_models.prompt_templates import CompletedPrompt
from backend.models.domain_models.storage_item import UploadableStream


def turn_prompt_into_file(
	prompt: CompletedPrompt,
) -> IO[bytes]:
	f = SpooledTemporaryFile(max_size=1024 * 1024, mode="w+b", encoding="utf-8")
	f.write(f"{prompt.text}\n\n".encode("utf-8"))
	f.write(b"manifest:\n")
	for entry in prompt.manifest:
		f.write(f"{entry}\n".encode("utf-8"))
	f.seek(0)
	return f
