"""
Domain entities for the Personalized Healthcare AI Recommender system.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional
from uuid import UUID, uuid4


@dataclass
class Patient:
    """Patient domain entity."""

    id: UUID
    name: str
    age: int
    gender: str
    medical_history: List[str]
    current_symptoms: List[str]
    vital_signs: Dict[str, float]
    lab_results: Dict[str, float]
    risk_factors: List[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        name: str,
        age: int,
        gender: str,
        medical_history: List[str],
        current_symptoms: List[str],
        vital_signs: Dict[str, float],
        lab_results: Dict[str, float],
        risk_factors: List[str],
    ) -> "Patient":
        """Create a new patient."""
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            name=name,
            age=age,
            gender=gender,
            medical_history=medical_history,
            current_symptoms=current_symptoms,
            vital_signs=vital_signs,
            lab_results=lab_results,
            risk_factors=risk_factors,
            created_at=now,
            updated_at=now,
        )

    def update_vitals(self, vital_signs: Dict[str, float]) -> None:
        """Update patient vital signs."""
        self.vital_signs.update(vital_signs)
        self.updated_at = datetime.now(timezone.utc)

    def update_lab_results(self, lab_results: Dict[str, float]) -> None:
        """Update patient lab results."""
        self.lab_results.update(lab_results)
        self.updated_at = datetime.now(timezone.utc)


@dataclass
class Treatment:
    """Treatment domain entity."""

    id: UUID
    name: str
    description: str
    category: str
    effectiveness_score: float
    side_effects: List[str]
    contraindications: List[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        name: str,
        description: str,
        category: str,
        effectiveness_score: float,
        side_effects: List[str],
        contraindications: List[str],
    ) -> "Treatment":
        """Create a new treatment."""
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            name=name,
            description=description,
            category=category,
            effectiveness_score=effectiveness_score,
            side_effects=side_effects,
            contraindications=contraindications,
            created_at=now,
            updated_at=now,
        )


@dataclass
class Recommendation:
    """Recommendation domain entity."""

    id: UUID
    patient_id: UUID
    treatment_id: UUID
    risk_score: float
    confidence_score: float
    causal_effect_estimate: float
    ranking_score: float
    clinical_reasoning: str
    alternative_treatments: List[Dict[str, str]]
    created_at: datetime

    @classmethod
    def create(
        cls,
        patient_id: UUID,
        treatment_id: UUID,
        risk_score: float,
        confidence_score: float,
        causal_effect_estimate: float,
        ranking_score: float,
        clinical_reasoning: str,
        alternative_treatments: List[Dict[str, str]],
    ) -> "Recommendation":
        """Create a new recommendation."""
        return cls(
            id=uuid4(),
            patient_id=patient_id,
            treatment_id=treatment_id,
            risk_score=risk_score,
            confidence_score=confidence_score,
            causal_effect_estimate=causal_effect_estimate,
            ranking_score=ranking_score,
            clinical_reasoning=clinical_reasoning,
            alternative_treatments=alternative_treatments,
            created_at=datetime.now(timezone.utc),
        )


@dataclass
class PredictionLog:
    """Prediction log domain entity."""

    id: UUID
    patient_id: UUID
    model_version: str
    input_features: Dict[str, float]
    predictions: Dict[str, float]
    explanations: Dict[str, float]
    timestamp: datetime

    @classmethod
    def create(
        cls,
        patient_id: UUID,
        model_version: str,
        input_features: Dict[str, float],
        predictions: Dict[str, float],
        explanations: Dict[str, float],
    ) -> "PredictionLog":
        """Create a new prediction log."""
        return cls(
            id=uuid4(),
            patient_id=patient_id,
            model_version=model_version,
            input_features=input_features,
            predictions=predictions,
            explanations=explanations,
            timestamp=datetime.now(timezone.utc),
        )


@dataclass
class ModelRegistry:
    """Model registry domain entity."""

    id: UUID
    name: str
    version: str
    model_type: str
    status: str  # active, deprecated, experimental
    metrics: Dict[str, float]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        name: str,
        version: str,
        model_type: str,
        status: str,
        metrics: Dict[str, float],
    ) -> "ModelRegistry":
        """Create a new model registry entry."""
        now = datetime.now(timezone.utc)
        return cls(
            id=uuid4(),
            name=name,
            version=version,
            model_type=model_type,
            status=status,
            metrics=metrics,
            created_at=now,
            updated_at=now,
        )
