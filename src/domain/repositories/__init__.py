"""
Repository interfaces for the domain layer.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities import ModelRegistry, Patient, PredictionLog, Recommendation, Treatment


class PatientRepository(ABC):
    """Abstract repository for patient operations."""

    @abstractmethod
    async def save(self, patient: Patient) -> None:
        """Save a patient."""
        pass

    @abstractmethod
    async def find_by_id(self, patient_id: UUID) -> Optional[Patient]:
        """Find patient by ID."""
        pass

    @abstractmethod
    async def find_all(self) -> List[Patient]:
        """Find all patients."""
        pass

    @abstractmethod
    async def update(self, patient: Patient) -> None:
        """Update a patient."""
        pass

    @abstractmethod
    async def delete(self, patient_id: UUID) -> None:
        """Delete a patient."""
        pass


class TreatmentRepository(ABC):
    """Abstract repository for treatment operations."""

    @abstractmethod
    async def save(self, treatment: Treatment) -> None:
        """Save a treatment."""
        pass

    @abstractmethod
    async def find_by_id(self, treatment_id: UUID) -> Optional[Treatment]:
        """Find treatment by ID."""
        pass

    @abstractmethod
    async def find_by_category(self, category: str) -> List[Treatment]:
        """Find treatments by category."""
        pass

    @abstractmethod
    async def find_all(self) -> List[Treatment]:
        """Find all treatments."""
        pass

    @abstractmethod
    async def update(self, treatment: Treatment) -> None:
        """Update a treatment."""
        pass

    @abstractmethod
    async def delete(self, treatment_id: UUID) -> None:
        """Delete a treatment."""
        pass


class RecommendationRepository(ABC):
    """Abstract repository for recommendation operations."""

    @abstractmethod
    async def save(self, recommendation: Recommendation) -> None:
        """Save a recommendation."""
        pass

    @abstractmethod
    async def find_by_patient_id(self, patient_id: UUID) -> List[Recommendation]:
        """Find recommendations by patient ID."""
        pass

    @abstractmethod
    async def find_by_id(self, recommendation_id: UUID) -> Optional[Recommendation]:
        """Find recommendation by ID."""
        pass

    @abstractmethod
    async def find_recent(self, limit: int = 10) -> List[Recommendation]:
        """Find recent recommendations."""
        pass


class PredictionLogRepository(ABC):
    """Abstract repository for prediction log operations."""

    @abstractmethod
    async def save(self, prediction_log: PredictionLog) -> None:
        """Save a prediction log."""
        pass

    @abstractmethod
    async def find_by_patient_id(self, patient_id: UUID) -> List[PredictionLog]:
        """Find prediction logs by patient ID."""
        pass

    @abstractmethod
    async def find_by_model_version(self, model_version: str) -> List[PredictionLog]:
        """Find prediction logs by model version."""
        pass

    @abstractmethod
    async def find_recent(self, limit: int = 100) -> List[PredictionLog]:
        """Find recent prediction logs."""
        pass


class ModelRegistryRepository(ABC):
    """Abstract repository for model registry operations."""

    @abstractmethod
    async def save(self, model: ModelRegistry) -> None:
        """Save a model registry entry."""
        pass

    @abstractmethod
    async def find_by_name_and_version(self, name: str, version: str) -> Optional[ModelRegistry]:
        """Find model by name and version."""
        pass

    @abstractmethod
    async def find_active_models(self) -> List[ModelRegistry]:
        """Find all active models."""
        pass

    @abstractmethod
    async def update_status(self, model_id: UUID, status: str) -> None:
        """Update model status."""
        pass
