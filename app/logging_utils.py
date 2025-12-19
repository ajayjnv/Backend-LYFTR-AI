import logging
import json
import time
import uuid
from typing import Any, Dict

class JsonLogger:
    def __init__(self, name: str = "app", level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(self._fmt())
            self.logger.addHandler(handler)

    def _fmt(self):
        class JsonFormatter(logging.Formatter):
            def format(self, record):
                base = {
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "level": record.levelname,
                    "message": record.getMessage(),
                }
                # merge extra if present
                if hasattr(record, "extra") and isinstance(record.extra, dict):
                    base.update(record.extra)
                return json.dumps(base, default=str)
        return JsonFormatter()

    def info(self, msg: str, **extra):
        self.logger.info(msg, extra={"extra": extra or {}})

    def error(self, msg: str, **extra):
        self.logger.error(msg, extra={"extra": extra or {}})

    def debug(self, msg: str, **extra):
        self.logger.debug(msg, extra={"extra": extra or {}})

# convenience instance (import as from app.logging_utils import logger)
logger = JsonLogger()
