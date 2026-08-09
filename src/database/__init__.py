"""
Database package — ORM models, session management, and repository implementations.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

from .session import get_db_session, create_tables, drop_tables

__all__ = ["get_db_session", "create_tables", "drop_tables"]
