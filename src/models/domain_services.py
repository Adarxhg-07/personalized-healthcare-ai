"""
Domain services containing core business logic interfaces.
"""

from abc import ABC, abstractmethod
from typing import Dict, List
from uuid import UUID

from .entities import Patient, Recommendation, Treatment
from .value_objects import (
    CausalEffect,
    ClinicalReasoning,
    ConfidenceScore,
    FeatureImportance,
    PatientProfile,
    RiskScore,
    TreatmentRanking,
)


class RiskAssessmentService(ABC):
    """Abstract service for patient risk assessment."""

    @abstractmethod
    async def assess_risk(self, patient: Patient) -> RiskScore:
        pass

    @abstractmethod
    async def calculate_patient_profile(self, patient: Patient) -> PatientProfile:
        pass


class TreatmentRecommendationService(ABC):
    """Abstract service for treatment recommendations."""

    @abstractmethod
    async def generate_recommendations(
        self, patient: Patient, available_treatments: List[Treatment]
    ) -> List[Recommendation]:
        pass

    @abstractmethod
    async def rank_treatments(
        self, patient: Patient, treatments: List[Treatment]
    ) -> List[TreatmentRanking]:
        pass

    @abstractmethod
    async def compare_alternatives(
        self, patient: Patient, treatment1: Treatment, treatment2: Treatment
    ) -> Dict[str, str]:
        pass


class CausalInferenceService(ABC):
    """Abstract service for causal effect estimation."""

    @abstractmethod
    async def estimate_treatment_effect(
        self, patient: Patient, treatment: Treatment
    ) -> CausalEffect:
        pass

    @abstractmethod
    async def simulate_outcomes(
        self, patient: Patient, treatments: List[Treatment]
    ) -> Dict[str, float]:
        pass


class ExplainabilityService(ABC):
    """Abstract service for model explainability."""

    @abstractmethod
    async def explain_prediction(
        self, patient: Patient, prediction: Dict[str, float]
    ) -> List[FeatureImportance]:
        pass

    @abstractmethod
    async def generate_clinical_reasoning(
        self, patient: Patient, recommendation: Recommendation
    ) -> ClinicalReasoning:
        pass


class ValidationService(ABC):
    """Abstract service for input validation."""

    @abstractmethod
    async def validate_patient_data(self, patient_data: Dict) -> bool:
        pass

    @abstractmethod
    async def validate_treatment_data(self, treatment_data: Dict) -> bool:
        pass
