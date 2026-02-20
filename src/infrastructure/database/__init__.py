"""
Database infrastructure package.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent.parent.parent / ".env"
load_dotenv(env_path)

from . import session
from .db_config import SessionLocal, engine

__all__ = ["engine", "SessionLocal", "session"]
