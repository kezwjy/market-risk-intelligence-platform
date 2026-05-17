"""
Structured logging setup for the Market Risk Intelligence Platform.

Provides a pre-configured logger that respects the LOG_LEVEL and LOG_FORMAT
settings from config.py. Import `get_logger` and call it with the module name.

Usage:
    from app.utils.logger import get_logger
    logger = get_logger(__name__)
    logger.info("Server started")
"""

from __future__ import annotations

import logging
import sys
from typing import Optional


def _build_formatter(log_format: str) -> logging.Formatter:
    """Return a formatter based on the requested format (text or json-like)."""
    if log_format.lower() == "json":
        # Minimal JSON-style format — replace with structlog/python-json-logger
        # in production if a full JSON sink is required.
        fmt = (
            '{"time": "%(asctime)s", "level": "%(levelname)s", '
            '"name": "%(name)s", "message": "%(message)s"}'
        )
    else:
        fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

    return logging.Formatter(fmt, datefmt="%Y-%m-%dT%H:%M:%S")


def configure_root_logger(log_level: str = "INFO", log_format: str = "text", log_file: Optional[str] = None) -> None:
    """
    Configure the root logger once at application startup.

    Args:
        log_level:  One of DEBUG, INFO, WARNING, ERROR, CRITICAL.
        log_format: "text" for human-readable output, "json" for structured logs.
        log_file:   Optional path to a log file. If empty/None, logs go to stdout only.
    """
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    formatter = _build_formatter(log_format)

    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    for handler in handlers:
        handler.setFormatter(formatter)

    logging.basicConfig(level=numeric_level, handlers=handlers, force=True)


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger.

    Args:
        name: Typically ``__name__`` of the calling module.

    Returns:
        A standard :class:`logging.Logger` instance.
    """
    return logging.getLogger(name)
