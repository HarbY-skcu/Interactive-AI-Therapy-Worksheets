import io
import json
import logging

from backend.infrastructure.loggers.helpers.request_context import request_id_var


def _lines(path):
  return [json.loads(line) for line in path.read_text().splitlines() if line]


class TestJsonLogger:

  def test_info_goes_only_to_status_log(self, configured_logging):
    logs, listener = configured_logging
    logging.getLogger("t").info("hello")
    listener.stop()
    status = _lines(logs / "status.log")
    assert status[0]["message"] == "hello"
    assert status[0]["level"] == "INFO"
    assert (logs / "errors.log").read_text() == ""

  def test_error_goes_only_to_error_log(self, configured_logging):
    logs, listener = configured_logging
    logging.getLogger("t").error("boom")
    listener.stop()
    assert _lines(logs / "errors.log")[0]["message"] == "boom"
    assert (logs / "status.log").read_text() == ""

  def test_json_fields_are_renamed(self, configured_logging):
    logs, listener = configured_logging
    logging.getLogger("t").info("x")
    listener.stop()
    record = _lines(logs / "status.log")[0]
    assert {"level", "timestamp", "logger", "function", "line", "thread_name"} <= record.keys()
    assert "levelname" not in record

  def test_warning_goes_to_stderr_only(self, configured_logging):
    logs, listener = configured_logging
    stream = io.StringIO()
    logging.getHandlerByName("stderr").setStream(stream)
    logging.getLogger("t").warning("careful")
    listener.stop()
    assert "WARNING - careful" in stream.getvalue()
    assert (logs / "errors.log").read_text() == ""
    assert (logs / "status.log").read_text() == ""

  def test_request_id_is_included_when_set(self, configured_logging):
    logs, listener = configured_logging
    token = request_id_var.set("req-1")
    try:
      logging.getLogger("t").info("with id")
    finally:
      request_id_var.reset(token)
    listener.stop()
    assert _lines(logs / "status.log")[0]["request_id"] == "req-1"

  def test_request_id_defaults_to_dash(self, configured_logging):
    logs, listener = configured_logging
    logging.getLogger("t").error("no id")
    listener.stop()
    assert _lines(logs / "errors.log")[0]["request_id"] == "-"
