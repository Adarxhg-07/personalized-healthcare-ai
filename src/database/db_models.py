"""
SQLAlchemy database models (ORM).
"""

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class PatientModel(Base):
    """Patient database model."""

    __tablename__ = "patients"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(50), nullable=False)
    medical_history = Column(JSON, nullable=False, default=list)
    current_symptoms = Column(JSON, nullable=False, default=list)
    vital_signs = Column(JSON, nullable=False, default=dict)
    lab_results = Column(JSON, nullable=False, default=dict)
    risk_factors = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    recommendations = relationship("RecommendationModel", back_populates="patient")
    prediction_logs = relationship("PredictionLogModel", back_populates="patient")


class TreatmentModel(Base):
    """Treatment database model."""

    __tablename__ = "treatments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    effectiveness_score = Column(Float, nullable=False)
    side_effects = Column(JSON, nullable=False, default=list)
    contraindications = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    recommendations = relationship("RecommendationModel", back_populates="treatment")


class RecommendationModel(Base):
    """Recommendation database model."""

    __tablename__ = "recommendations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    patient_id = Column(String(36), ForeignKey("patients.id"), nullable=False)
    treatment_id = Column(String(36), ForeignKey("treatments.id"), nullable=False)
    risk_score = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    causal_effect_estimate = Column(Float, nullable=False)
    ranking_score = Column(Float, nullable=False)
    clinical_reasoning = Column(Text, nullable=False)
    alternative_treatments = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    patient = relationship("PatientModel", back_populates="recommendations")
    treatment = relationship("TreatmentModel", back_populates="recommendations")


class PredictionLogModel(Base):
    """Prediction log database model."""

    __tablename__ = "prediction_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    patient_id = Column(String(36), ForeignKey("patients.id"), nullable=False)
    model_version = Column(String(50), nullable=False)
    input_features = Column(JSON, nullable=False)
    predictions = Column(JSON, nullable=False)
    explanations = Column(JSON, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # Relationships
    patient = relationship("PatientModel", back_populates="prediction_logs")


class ModelRegistryModel(Base):
    """Model registry database model."""

    __tablename__ = "model_registry"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)
    version = Column(String(50), nullable=False)
    model_type = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False)
    metrics = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
