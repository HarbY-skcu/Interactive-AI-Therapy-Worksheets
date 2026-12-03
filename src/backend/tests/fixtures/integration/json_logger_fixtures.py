import logging, logging.config
import pytest
from backend.infrastructure.loggers.json_logger import setup_logging

@pytest.fixture
def configured_logging(tmp_path, monkeypatch):
	(tmp_path / "logs").mkdir()
	monkeypatch.chdir(tmp_path)

	root = logging.getLogger()
	saved_handlers, saved_level = root.handlers[:], root.level
	setup_logging()

	listener = logging.getHandlerByName("queue_handler").listener
	yield tmp_path / "logs", listener
	listener.stop()
	for h in root.handlers[:]:
		root.removeHandler(h)
		h.close()
	root.handlers = saved_handlers
	root.setLevel(saved_level)