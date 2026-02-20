"""
Domain services containing core business logic.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from uuid import UUID

from ..entities import Patient, Recommendation, Treatment
from ..value_objects import (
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
        """Assess patient risk based on profile."""
        pass

    @abstractmethod
    async def calculate_patient_profile(self, patient: Patient) -> PatientProfile:
        """Calculate patient profile summary."""
        pass


class TreatmentRecommendationService(ABC):
    """Abstract service for treatment recommendations."""

    @abstractmethod
    async def generate_recommendations(
        self, patient: Patient, available_treatments: List[Treatment]
    ) -> List[Recommendation]:
        """Generate personalized treatment recommendations."""
        pass

    @abstractmethod
    async def rank_treatments(
        self, patient: Patient, treatments: List[Treatment]
    ) -> List[TreatmentRanking]:
        """Rank treatments for a patient."""
        pass

    @abstractmethod
    async def compare_alternatives(
        self, patient: Patient, treatment1: Treatment, treatment2: Treatment
    ) -> Dict[str, str]:
        """Compare two treatment alternatives."""
        pass


class CausalInferenceService(ABC):
    """Abstract service for causal effect estimation."""

    @abstractmethod
    async def estimate_treatment_effect(
        self, patient: Patient, treatment: Treatment
    ) -> CausalEffect:
        """Estimate causal effect of treatment on patient."""
        pass

    @abstractmethod
    async def simulate_outcomes(
        self, patient: Patient, treatments: List[Treatment]
    ) -> Dict[str, float]:
        """Simulate potential outcomes for different treatments."""
        pass


class ExplainabilityService(ABC):
    """Abstract service for model explainability."""

    @abstractmethod
    async def explain_prediction(
        self, patient: Patient, prediction: Dict[str, float]
    ) -> List[FeatureImportance]:
        """Explain prediction using feature importance."""
        pass

    @abstractmethod
    async def generate_clinical_reasoning(
        self, patient: Patient, recommendation: Recommendation
    ) -> ClinicalReasoning:
        """Generate clinical reasoning for recommendation."""
        pass


class ValidationService(ABC):
    """Abstract service for input validation."""

    @abstractmethod
    async def validate_patient_data(self, patient_data: Dict) -> bool:
        """Validate patient input data."""
        pass

    @abstractmethod
    async def validate_treatment_data(self, treatment_data: Dict) -> bool:
        """Validate treatment data."""
        pass
