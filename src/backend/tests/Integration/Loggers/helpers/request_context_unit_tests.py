import asyncio
import logging
import uuid

import pytest

from backend.infrastructure.loggers.helpers.request_context import (
  InfoFilter,
  RequestIdFilter,
  request_id_var,
  resolve_request_id,
)


def _record(level: int = logging.INFO) -> logging.LogRecord:
  return logging.LogRecord("n", level, "p", 1, "m", None, None)


class TestResolveRequestId:

  @pytest.mark.parametrize("rid", ["abc-123", "a.b_c", "A" * 128])
  def test_valid_ids_pass_through(self, rid):
    assert resolve_request_id(rid) == rid

  @pytest.mark.parametrize("rid", [None, "", "has space", "a" * 129, "bad\nid", "x;drop"])
  def test_invalid_ids_are_replaced_with_uuid(self, rid):
    out = resolve_request_id(rid)
    assert out != rid
    assert str(uuid.UUID(out)) == out


class TestRequestIdFilter:

  def test_defaults_to_dash(self):
    record = _record()
    assert RequestIdFilter().filter(record) is True
    assert record.request_id == "-"

  def test_uses_context_var(self):
    token = request_id_var.set("req-1")
    try:
      record = _record()
      RequestIdFilter().filter(record)
      assert record.request_id == "req-1"
    finally:
      request_id_var.reset(token)

  @pytest.mark.asyncio
  async def test_request_id_is_isolated_between_tasks(self):
    async def work(rid: str) -> str | None:
      request_id_var.set(rid)
      await asyncio.sleep(0)
      return request_id_var.get()

    assert await asyncio.gather(work("a"), work("b")) == ["a", "b"]
    assert request_id_var.get() is None


class TestInfoFilter:

  @pytest.mark.parametrize(
    "level,keep",
    [(logging.DEBUG, False), (logging.INFO, True), (logging.WARNING, False), (logging.ERROR, False)],
  )
  def test_only_info_passes(self, level, keep):
    assert InfoFilter().filter(_record(level)) is keep
