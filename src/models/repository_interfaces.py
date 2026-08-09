"""
Repository interfaces for the domain layer.
These abstract classes define the contract that database implementations must follow.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from .entities import ModelRegistry, Patient, PredictionLog, Recommendation, Treatment


class PatientRepository(ABC):
    """Abstract repository for patient operations."""

    @abstractmethod
    async def save(self, patient: Patient) -> None:
        pass

    @abstractmethod
    async def find_by_id(self, patient_id: UUID) -> Optional[Patient]:
        pass

    @abstractmethod
    async def find_all(self) -> List[Patient]:
        pass

    @abstractmethod
    async def update(self, patient: Patient) -> None:
        pass

    @abstractmethod
    async def delete(self, patient_id: UUID) -> None:
        pass


class TreatmentRepository(ABC):
    """Abstract repository for treatment operations."""

    @abstractmethod
    async def save(self, treatment: Treatment) -> None:
        pass

    @abstractmethod
    async def find_by_id(self, treatment_id: UUID) -> Optional[Treatment]:
        pass

    @abstractmethod
    async def find_by_category(self, category: str) -> List[Treatment]:
        pass

    @abstractmethod
    async def find_all(self) -> List[Treatment]:
        pass

    @abstractmethod
    async def update(self, treatment: Treatment) -> None:
        pass

    @abstractmethod
    async def delete(self, treatment_id: UUID) -> None:
        pass


class RecommendationRepository(ABC):
    """Abstract repository for recommendation operations."""

    @abstractmethod
    async def save(self, recommendation: Recommendation) -> None:
        pass

    @abstractmethod
    async def find_by_patient_id(self, patient_id: UUID) -> List[Recommendation]:
        pass

    @abstractmethod
    async def find_by_id(self, recommendation_id: UUID) -> Optional[Recommendation]:
        pass

    @abstractmethod
    async def find_recent(self, limit: int = 10) -> List[Recommendation]:
        pass


class PredictionLogRepository(ABC):
    """Abstract repository for prediction log operations."""

    @abstractmethod
    async def save(self, prediction_log: PredictionLog) -> None:
        pass

    @abstractmethod
    async def find_by_patient_id(self, patient_id: UUID) -> List[PredictionLog]:
        pass

    @abstractmethod
    async def find_by_model_version(self, model_version: str) -> List[PredictionLog]:
        pass

    @abstractmethod
    async def find_recent(self, limit: int = 100) -> List[PredictionLog]:
        pass


class ModelRegistryRepository(ABC):
    """Abstract repository for model registry operations."""

    @abstractmethod
    async def save(self, model: ModelRegistry) -> None:
        pass

    @abstractmethod
    async def find_by_name_and_version(self, name: str, version: str) -> Optional[ModelRegistry]:
        pass

    @abstractmethod
    async def find_active_models(self) -> List[ModelRegistry]:
        pass

    @abstractmethod
    async def update_status(self, model_id: UUID, status: str) -> None:
        pass
