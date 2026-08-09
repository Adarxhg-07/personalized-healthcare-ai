"""
Compatibility wrapper for backend.app.
Re-exports the FastAPI app from src.api.main.
"""

from src.api.main import app

__all__ = ["app"]
