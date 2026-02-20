"""
Value objects for the domain layer.
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class RiskScore:
    """Value object for risk score."""

    value: float
    category: str
    confidence: float

    def __post_init__(self):
        if not 0 <= self.value <= 1:
            raise ValueError("Risk score must be between 0 and 1")
        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")


@dataclass(frozen=True)
class ConfidenceScore:
    """Value object for confidence score."""

    value: float
    method: str

    def __post_init__(self):
        if not 0 <= self.value <= 1:
            raise ValueError("Confidence score must be between 0 and 1")


@dataclass(frozen=True)
class CausalEffect:
    """Value object for causal treatment effect."""

    estimate: float
    standard_error: float
    confidence_interval: tuple[float, float]
    method: str


@dataclass(frozen=True)
class FeatureImportance:
    """Value object for feature importance."""

    feature_name: str
    importance_score: float
    direction: str  # positive, negative


@dataclass(frozen=True)
class TreatmentRanking:
    """Value object for treatment ranking."""

    treatment_id: str
    score: float
    rank: int
    reasons: List[str]


@dataclass(frozen=True)
class ClinicalReasoning:
    """Value object for clinical reasoning."""

    summary: str
    key_factors: List[str]
    evidence_based_score: float
    alternative_considerations: List[str]


@dataclass(frozen=True)
class PatientProfile:
    """Value object for patient profile summary."""

    age_group: str
    risk_category: str
    comorbidity_count: int
    severity_score: float
