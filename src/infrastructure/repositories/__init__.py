"""
Infrastructure repository implementations.

This module provides concrete implementations of domain repositories
using various infrastructure technologies (database, external APIs, etc.).
"""

# Import concrete implementations from database layer
from src.infrastructure.database.repositories import (
    SQLAlchemyModelRegistryRepository,
    SQLAlchemyPatientRepository,
    SQLAlchemyPredictionLogRepository,
    SQLAlchemyRecommendationRepository,
    SQLAlchemyTreatmentRepository,
)

# Re-export for convenience
__all__ = [
    "SQLAlchemyModelRegistryRepository",
    "SQLAlchemyPatientRepository",
    "SQLAlchemyPredictionLogRepository",
    "SQLAlchemyRecommendationRepository",
    "SQLAlchemyTreatmentRepository",
]</content>
<parameter name="filePath">c:\Users\ag128\Desktop\personalized-healthcare-ai\src\infrastructure\repositories\__init__.py