"""
Main FastAPI application entry point.
"""

from .v1.dependencies import create_application

app = create_application()
