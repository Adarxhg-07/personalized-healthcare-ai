"""
Main FastAPI application entry point.
"""

from .dependencies import create_application

app = create_application()
