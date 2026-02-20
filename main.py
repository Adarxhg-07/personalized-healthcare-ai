"""
Main entry point for the Healthcare AI backend.
"""

import uvicorn

from src.core.config import settings
from src.core.logging import setup_logging


def main():
    """Run the FastAPI application."""
    setup_logging()

    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        workers=settings.api_workers,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
