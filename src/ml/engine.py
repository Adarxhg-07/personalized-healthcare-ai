"""
ML Engine — coordinates model training, inference, and management.
"""

import asyncio
import os
from typing import Dict, List, Optional

import joblib
import numpy as np
import pandas as pd

from src.config import settings
from src.models.entities import Patient
from .implementations import (
    CausalEffectModel,
    GradientBoostingRiskModel,
    HealthcareFeaturePipeline,
    SHAPExplainabilityEngine,
    TreatmentRankingModel,
)


class MLEngine:
    """Main ML engine coordinating all ML operations."""

    def __init__(self):
        self.feature_pipeline = HealthcareFeaturePipeline()
        self.risk_model = GradientBoostingRiskModel()
        self.causal_model = CausalEffectModel()
        self.ranking_model = TreatmentRankingModel()
        self.explainer = None

        # Ensure model directory exists
        os.makedirs(settings.model_path, exist_ok=True)

    async def load_models(self) -> None:
        """Load all trained models."""
        try:
            if os.path.exists(settings.feature_pipeline_path):
                self.feature_pipeline.load(settings.feature_pipeline_path)

            if os.path.exists(settings.risk_model_path):
                self.risk_model.load(settings.risk_model_path)

            if os.path.exists(settings.causal_model_path):
                self.causal_model.load(settings.causal_model_path)

            if os.path.exists(settings.ranking_model_path):
                self.ranking_model.load(settings.ranking_model_path)

            self.explainer = SHAPExplainabilityEngine(self.risk_model)

        except Exception as e:
            print(f"Error loading models: {e}")

    async def train_models(self, training_data: pd.DataFrame) -> Dict[str, float]:
        """Train all ML models."""
        feature_cols = [
            col for col in training_data.columns if col not in ["target", "treatment", "patient_id"]
        ]
        X = training_data[feature_cols]
        y_risk = training_data["target"]
        y_ranking = training_data.get("effectiveness", y_risk)
        treatment = training_data.get("treatment", pd.Series([0] * len(training_data)))

        X_processed = self.feature_pipeline.fit_transform(X)

        self.risk_model.fit(X_processed, y_risk)
        self.causal_model.fit(X_processed, y_risk, treatment)
        self.ranking_model.fit(X_processed, y_ranking)

        self.feature_pipeline.save(settings.feature_pipeline_path)
        self.risk_model.save(settings.risk_model_path)
        self.causal_model.save(settings.causal_model_path)
        self.ranking_model.save(settings.ranking_model_path)

        self.explainer = SHAPExplainabilityEngine(self.risk_model)

        metrics = {
            "risk_model_accuracy": getattr(self.risk_model, "accuracy", 0.0),
            "models_trained": 3,
        }

        return metrics

    async def predict_risk(self, patient: Patient) -> Dict[str, float]:
        """Predict patient risk."""
        features = self._patient_to_features(patient)
        X = pd.DataFrame([features])
        X_processed = self.feature_pipeline.transform(X)
        risk_score = float(self.risk_model.predict_proba(X_processed)[0])
        confidence = self._calculate_confidence(X_processed)
        return {"risk_score": risk_score, "confidence": confidence}

    async def predict_causal_effect(
        self, patient: Patient, treatment_features: Dict
    ) -> Dict[str, float]:
        """Predict causal treatment effect."""
        features = self._patient_to_features(patient)
        features.update(treatment_features)
        X = pd.DataFrame([features])
        X_processed = self.feature_pipeline.transform(X)
        causal_effect = float(self.causal_model.predict(X_processed)[0])
        return {"causal_effect": causal_effect, "effect_confidence": 0.8}

    async def rank_treatments(
        self, patient: Patient, treatments: List[Dict]
    ) -> List[Dict[str, float]]:
        """Rank treatments for patient."""
        rankings = []
        for treatment in treatments:
            features = self._patient_to_features(patient)
            features.update(treatment)
            X = pd.DataFrame([features])
            X_processed = self.feature_pipeline.transform(X)
            score = float(self.ranking_model.predict(X_processed)[0])
            rankings.append(
                {
                    "treatment_id": treatment.get("id", "unknown"),
                    "ranking_score": score,
                    "confidence": 0.8,
                }
            )
        rankings.sort(key=lambda x: x["ranking_score"], reverse=True)
        return rankings

    async def explain_prediction(self, patient: Patient) -> Dict[str, float]:
        """Explain risk prediction."""
        if self.explainer is None:
            return {}
        features = self._patient_to_features(patient)
        X = pd.DataFrame([features])
        X_processed = self.feature_pipeline.transform(X)
        explanation = self.explainer.explain_prediction(X_processed)
        return explanation

    def _patient_to_features(self, patient: Patient) -> Dict[str, float]:
        """Convert patient entity to feature dictionary."""
        features = {
            "age": float(patient.age),
            "gender_male": 1.0 if patient.gender.lower() == "male" else 0.0,
            "gender_female": 1.0 if patient.gender.lower() == "female" else 0.0,
            "medical_history_count": len(patient.medical_history),
            "current_symptoms_count": len(patient.current_symptoms),
            "risk_factors_count": len(patient.risk_factors),
        }
        features.update(patient.vital_signs)
        features.update(patient.lab_results)
        return features

    def _calculate_confidence(self, X: pd.DataFrame) -> float:
        """Calculate prediction confidence."""
        completeness = X.notna().mean().mean()
        return min(completeness * 0.9 + 0.1, 1.0)
