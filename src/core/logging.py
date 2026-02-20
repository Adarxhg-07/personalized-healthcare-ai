"""
Logging configuration for the application.
"""

import logging
import sys
from typing import Any, Dict

from .config import settings


def setup_logging() -> None:
    """Setup application logging configuration."""

    # Create logger
    logger = logging.getLogger("healthcare_ai")
    logger.setLevel(getattr(logging, settings.log_level.upper()))

    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Create formatter
    if settings.log_format == "json":
        formatter = logging.Formatter(
            '{"timestamp": "%(asctime)s", "level": "%(levelname)s", '
            '"logger": "%(name)s", "message": "%(message)s", '
            '"module": "%(module)s", "function": "%(funcName)s", "line": %(lineno)d}'
        )
    else:
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (optional)
    if settings.log_level.upper() in ["DEBUG", "INFO"]:
        file_handler = logging.FileHandler("healthcare_ai.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)


# Global logger instance
logger = logging.getLogger("healthcare_ai")
