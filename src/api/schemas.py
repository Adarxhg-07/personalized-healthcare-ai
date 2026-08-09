"""
Pydantic schemas for API requests and responses.
"""

from typing import Dict, List, Optional, Union
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class PatientCreateRequest(BaseModel):
    """Request schema for creating a patient."""

    name: str = Field(..., min_length=1, max_length=255)
    age: int = Field(..., ge=0, le=150)
    gender: str = Field(..., pattern="^(male|female|other)$")
    medical_history: List[str] = Field(default_factory=list)
    current_symptoms: List[str] = Field(default_factory=list)
    vital_signs: Dict[str, float] = Field(default_factory=dict)
    lab_results: Dict[str, float] = Field(default_factory=dict)
    risk_factors: List[str] = Field(default_factory=list)


class PatientResponse(BaseModel):
    """Response schema for patient data."""

    id: Union[UUID, str]
    name: str
    age: int
    gender: str
    created_at: str
    
    @field_validator('id', mode='before')
    @classmethod
    def convert_id(cls, v):
        if isinstance(v, str):
            try:
                return UUID(v)
            except (ValueError, TypeError):
                return v
        return v


class TreatmentCreateRequest(BaseModel):
    """Request schema for creating a treatment."""

    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1, max_length=100)
    effectiveness_score: float = Field(..., ge=0.0, le=1.0)
    side_effects: List[str] = Field(default_factory=list)
    contraindications: List[str] = Field(default_factory=list)


class TreatmentResponse(BaseModel):
    """Response schema for treatment data."""

    id: UUID
    name: str
    description: str
    category: str
    effectiveness_score: float
    side_effects: List[str]
    contraindications: List[str]


class RecommendationResponse(BaseModel):
    """Response schema for recommendation data."""

    id: UUID
    patient_id: UUID
    treatment_id: UUID
    risk_score: float
    confidence_score: float
    causal_effect_estimate: float
    ranking_score: float
    clinical_reasoning: str
    alternative_treatments: List[Dict[str, str]]
    created_at: str


class ExplanationResponse(BaseModel):
    """Response schema for prediction explanations."""

    feature_importance: Dict[str, float]


class HealthCheckResponse(BaseModel):
    """Response schema for health check."""

    status: str
    version: str
    database: str
    ml_models: str


class ErrorResponse(BaseModel):
    """Response schema for errors."""

    error: str
    message: str
    details: Optional[Dict] = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
