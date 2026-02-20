"""
Application services implementing business logic.
"""

from typing import AsyncGenerator, Dict, List, Optional
from uuid import UUID

from src.domain.entities import Patient, PredictionLog, Recommendation, Treatment
from src.domain.repositories import (
    PatientRepository,
    PredictionLogRepository,
    RecommendationRepository,
    TreatmentRepository,
)
from src.infrastructure.database.repositories import (
    SQLAlchemyPatientRepository,
    SQLAlchemyPredictionLogRepository,
    SQLAlchemyRecommendationRepository,
    SQLAlchemyTreatmentRepository,
)
from src.infrastructure.database.session import get_db_session
from src.ml_engine.engine import MLEngine


# Map symptoms to treatment categories for relevance-based ranking
SYMPTOM_CATEGORY_MAP = {
    # Cardiovascular
    "chest pain": "cardiovascular",
    "palpitations": "cardiovascular",
    "swelling": "cardiovascular",
    # Pulmonology
    "cough": "pulmonology",
    "shortness of breath": "pulmonology",
    "wheezing": "pulmonology",
    # Infectious disease
    "fever": "infectious_disease",
    "sore throat": "infectious_disease",
    "loss of taste/smell": "infectious_disease",
    "rash": "infectious_disease",
    # Gastroenterology
    "nausea": "gastroenterology",
    "vomiting": "gastroenterology",
    "diarrhea": "gastroenterology",
    "abdominal pain": "gastroenterology",
    # Rheumatology
    "joint pain": "rheumatology",
    "muscle pain": "rheumatology",
    # Psychiatry
    "insomnia": "psychiatry",
    "anxiety": "psychiatry",
    "depression": "psychiatry",
    # Endocrinology
    "fatigue": "endocrinology",
    "excessive thirst": "endocrinology",
    "frequent urination": "endocrinology",
    # General / multiple categories
    "headache": "general",
    "dizziness": "general",
}


class HealthcareRecommendationService:
    """Main service for healthcare recommendations."""

    def __init__(
        self,
        patient_repo: PatientRepository,
        treatment_repo: TreatmentRepository,
        recommendation_repo: RecommendationRepository,
        prediction_log_repo: PredictionLogRepository,
        ml_engine: Optional[MLEngine] = None,
    ):
        self.patient_repo = patient_repo
        self.treatment_repo = treatment_repo
        self.recommendation_repo = recommendation_repo
        self.prediction_log_repo = prediction_log_repo
        self.ml_engine = ml_engine

    async def create_patient(self, patient_data: Dict) -> Patient:
        """Create a new patient."""
        patient = Patient.create(
            name=patient_data["name"],
            age=patient_data["age"],
            gender=patient_data["gender"],
            medical_history=patient_data.get("medical_history", []),
            current_symptoms=patient_data.get("current_symptoms", []),
            vital_signs=patient_data.get("vital_signs", {}),
            lab_results=patient_data.get("lab_results", {}),
            risk_factors=patient_data.get("risk_factors", []),
        )
        await self.patient_repo.save(patient)
        return patient

    async def get_patient(self, patient_id: UUID) -> Optional[Patient]:
        """Get patient by ID."""
        return await self.patient_repo.find_by_id(patient_id)

    async def generate_recommendation(self, patient_id: UUID) -> Optional[Recommendation]:
        """Generate treatment recommendation for patient."""
        patient = await self.patient_repo.find_by_id(patient_id)
        if not patient:
            return None

        # Get available treatments
        treatments = await self.treatment_repo.find_all()
        if not treatments:
            return None

        # Assess risk
        risk_result = await self._predict_risk(patient)

        # Rank treatments
        treatment_dicts = [
            {
                "id": str(t.id),
                "name": t.name,
                "effectiveness_score": t.effectiveness_score,
                "category": t.category,
            }
            for t in treatments
        ]
        if self._ml_engine_ready():
            rankings = await self.ml_engine.rank_treatments(patient, treatment_dicts)
        else:
            rankings = await self._rank_treatments(patient, treatment_dicts, risk_result)

        # Get top treatment
        top_treatment_id = UUID(rankings[0]["treatment_id"])
        top_treatment = next((t for t in treatments if t.id == top_treatment_id), None)
        if not top_treatment:
            return None

        # Calculate causal effect
        causal_result = await self._predict_causal_effect(
            patient,
            {"treatment_effectiveness": top_treatment.effectiveness_score},
            risk_result,
        )

        # Generate clinical reasoning
        clinical_reasoning = self._generate_clinical_reasoning(
            patient, top_treatment, risk_result, causal_result
        )

        # Create alternative treatments comparison
        alternative_treatments = self._generate_alternatives(treatments, rankings)

        # Create recommendation
        recommendation = Recommendation.create(
            patient_id=patient_id,
            treatment_id=top_treatment.id,
            risk_score=risk_result["risk_score"],
            confidence_score=risk_result["confidence"],
            causal_effect_estimate=causal_result["causal_effect"],
            ranking_score=rankings[0]["ranking_score"],
            clinical_reasoning=clinical_reasoning,
            alternative_treatments=alternative_treatments,
        )

        # Save recommendation
        await self.recommendation_repo.save(recommendation)

        # Log prediction
        await self._log_prediction(patient, recommendation, rankings[0])

        return recommendation

    async def get_patient_recommendations(self, patient_id: UUID) -> List[Recommendation]:
        """Get recommendations for patient."""
        return await self.recommendation_repo.find_by_patient_id(patient_id)

    async def get_explanation(self, patient_id: UUID) -> Dict[str, float]:
        """Get prediction explanation for patient."""
        patient = await self.patient_repo.find_by_id(patient_id)
        if not patient:
            return {}

        return await self._explain_prediction(patient)

    def _generate_clinical_reasoning(
        self, patient: Patient, treatment: Treatment, risk_result: Dict, causal_result: Dict
    ) -> str:
        """Generate clinical reasoning text."""
        reasoning = f"Patient {patient.name} (age {patient.age}) "

        if risk_result["risk_score"] > 0.7:
            reasoning += "shows high risk indicators. "
        elif risk_result["risk_score"] > 0.4:
            reasoning += "shows moderate risk indicators. "
        else:
            reasoning += "shows low risk indicators. "

        reasoning += f"Recommended treatment: {treatment.name}. "
        reasoning += f"Expected causal improvement: {causal_result['causal_effect']:.2f}. "
        reasoning += f"Confidence in recommendation: {risk_result['confidence']:.2f}."

        return reasoning

    def _generate_alternatives(
        self, treatments: List[Treatment], rankings: List[Dict]
    ) -> List[Dict[str, str]]:
        """Generate alternative treatment comparisons."""
        alternatives = []
        for ranking in rankings[1:4]:  # Top 3 alternatives
            treatment = next((t for t in treatments if str(t.id) == ranking["treatment_id"]), None)
            if treatment:
                alternatives.append(
                    {
                        "name": treatment.name,
                        "comparison": f"Alternative with score {ranking['ranking_score']:.2f}",
                        "pros": f"Category: {treatment.category}",
                        "cons": f"Side effects: {', '.join(treatment.side_effects[:2])}",
                    }
                )
        return alternatives

    async def _log_prediction(
        self, patient: Patient, recommendation: Recommendation, ranking: Dict
    ) -> None:
        """Log prediction for audit."""
        features = {
            "age": patient.age,
            "gender": patient.gender,
            "symptoms_count": len(patient.current_symptoms),
            "risk_factors_count": len(patient.risk_factors),
        }

        predictions = {
            "risk_score": recommendation.risk_score,
            "causal_effect": recommendation.causal_effect_estimate,
            "ranking_score": recommendation.ranking_score,
        }

        explanations = await self._explain_prediction(patient)

        prediction_log = PredictionLog.create(
            patient_id=patient.id,
            model_version="v1.0",
            input_features=features,
            predictions=predictions,
            explanations=explanations,
        )

        await self.prediction_log_repo.save(prediction_log)

    def _ml_engine_ready(self) -> bool:
        """Return True only when all model artifacts are loaded and fitted."""
        if not self.ml_engine:
            return False

        return all(
            [
                getattr(self.ml_engine.feature_pipeline, "is_fitted", False),
                getattr(self.ml_engine.risk_model, "is_fitted", False),
                getattr(self.ml_engine.causal_model, "is_fitted", False),
                getattr(self.ml_engine.ranking_model, "is_fitted", False),
            ]
        )

    async def _predict_risk(self, patient: Patient) -> Dict[str, float]:
        """Predict risk using ML models when available, or safe heuristics."""
        if self._ml_engine_ready():
            return await self.ml_engine.predict_risk(patient)

        vital_signs = patient.vital_signs or {}
        lab_results = patient.lab_results or {}

        risk_score = 0.05
        risk_score += min(patient.age / 150.0, 1.0) * 0.25
        risk_score += min(len(patient.risk_factors) / 10.0, 1.0) * 0.35
        risk_score += min(len(patient.current_symptoms) / 10.0, 1.0) * 0.2

        if vital_signs.get("heart_rate", 70) > 100:
            risk_score += 0.05
        if vital_signs.get("blood_pressure_systolic", 120) >= 140:
            risk_score += 0.07
        if vital_signs.get("oxygen_saturation", 98) < 94:
            risk_score += 0.12
        if lab_results.get("glucose", 100) > 140:
            risk_score += 0.06
        if lab_results.get("cholesterol", 200) > 240:
            risk_score += 0.04

        bounded_risk = max(0.01, min(risk_score, 0.99))
        confidence = max(0.5, min(0.95, 0.6 + (len(lab_results) + len(vital_signs)) * 0.03))

        return {
            "risk_score": bounded_risk,
            "confidence": confidence,
        }

    async def _rank_treatments(
        self,
        patient: Patient,
        treatments: List[Dict],
        risk_result: Dict[str, float],
    ) -> List[Dict[str, float]]:
        """Rank treatments with symptom-aware heuristics when ML ranking is unavailable."""
        rankings: List[Dict[str, float]] = []
        risk_score = float(risk_result["risk_score"])

        # Determine which treatment categories are relevant to the patient's symptoms
        relevant_categories = set()
        for symptom in patient.current_symptoms:
            cat = SYMPTOM_CATEGORY_MAP.get(symptom.lower().strip())
            if cat and cat != "general":
                relevant_categories.add(cat)

        for treatment in treatments:
            effectiveness = float(treatment.get("effectiveness_score", 0.0))
            category = str(treatment.get("category", "")).lower()

            # --- Symptom relevance bonus (0-1) ---
            symptom_relevance = 0.0
            if relevant_categories:
                if category in relevant_categories:
                    symptom_relevance = 1.0
                else:
                    symptom_relevance = 0.1  # small baseline for unmatched categories

            # --- Vital-sign bonus (keeps original logic as a small extra signal) ---
            vital_bonus = 0.0
            if (
                "cardio" in category
                and patient.vital_signs.get("blood_pressure_systolic", 0) >= 140
            ):
                vital_bonus = 0.05
            elif "endocrinology" in category and patient.lab_results.get("glucose", 0) > 125:
                vital_bonus = 0.05
            elif (
                "pulmonology" in category
                and patient.vital_signs.get("oxygen_saturation", 100) < 94
            ):
                vital_bonus = 0.05

            # --- New formula: balanced across effectiveness, relevance, and risk ---
            ranking_score = max(
                0.0,
                min(
                    1.0,
                    (effectiveness * 0.50)
                    + (symptom_relevance * 0.25)
                    + ((1 - risk_score) * 0.25)
                    + vital_bonus,
                ),
            )

            rankings.append(
                {
                    "treatment_id": treatment.get("id", "unknown"),
                    "ranking_score": ranking_score,
                    "confidence": 0.65,
                }
            )

        rankings.sort(key=lambda item: item["ranking_score"], reverse=True)
        return rankings

    async def _predict_causal_effect(
        self,
        patient: Patient,
        treatment_features: Dict,
        risk_result: Dict[str, float],
    ) -> Dict[str, float]:
        """Estimate treatment effect with ML model or deterministic fallback."""
        if self._ml_engine_ready():
            return await self.ml_engine.predict_causal_effect(patient, treatment_features)

        treatment_effectiveness = float(treatment_features.get("treatment_effectiveness", 0.5))
        risk_score = float(risk_result.get("risk_score", 0.5))

        causal_effect = max(0.01, min(0.99, treatment_effectiveness * (1 - (risk_score * 0.35))))
        return {
            "causal_effect": causal_effect,
            "effect_confidence": 0.6,
        }

    async def _explain_prediction(self, patient: Patient) -> Dict[str, float]:
        """Return feature importance from ML explainer or fallback weights."""
        if self._ml_engine_ready():
            return await self.ml_engine.explain_prediction(patient)

        vital_signs = patient.vital_signs or {}
        lab_results = patient.lab_results or {}
        feature_importance = {
            "age": round(min(patient.age / 100.0, 1.0), 4),
            "risk_factors_count": round(min(len(patient.risk_factors) / 8.0, 1.0), 4),
            "current_symptoms_count": round(min(len(patient.current_symptoms) / 8.0, 1.0), 4),
            "blood_pressure_systolic": round(
                min(vital_signs.get("blood_pressure_systolic", 120) / 180.0, 1.0), 4
            ),
            "oxygen_saturation": round(
                max(0.0, min((100 - vital_signs.get("oxygen_saturation", 98)) / 15.0, 1.0)), 4
            ),
            "glucose": round(min(lab_results.get("glucose", 100) / 220.0, 1.0), 4),
            "cholesterol": round(min(lab_results.get("cholesterol", 200) / 320.0, 1.0), 4),
        }

        return feature_importance


class TreatmentManagementService:
    """Service for managing treatments."""

    def __init__(self, treatment_repo: TreatmentRepository):
        self.treatment_repo = treatment_repo

    async def create_treatment(self, treatment_data: Dict) -> Treatment:
        """Create a new treatment."""
        treatment = Treatment.create(
            name=treatment_data["name"],
            description=treatment_data["description"],
            category=treatment_data["category"],
            effectiveness_score=treatment_data["effectiveness_score"],
            side_effects=treatment_data.get("side_effects", []),
            contraindications=treatment_data.get("contraindications", []),
        )
        await self.treatment_repo.save(treatment)
        return treatment

    async def get_treatments_by_category(self, category: str) -> List[Treatment]:
        """Get treatments by category."""
        return await self.treatment_repo.find_by_category(category)

    async def get_explanation(self, patient_id: UUID) -> Dict[str, float]:
        """Get prediction explanation for a patient."""
        patient = await self.patient_repo.find_by_id(patient_id)
        if not patient:
            raise ValueError("Patient not found")

        return await self._explain_prediction(patient)

    async def get_all_treatments(self) -> List[Treatment]:
        """Get all treatments."""
        return await self.treatment_repo.find_all()


class TreatmentManagementService:
    """Service for treatment management operations."""

    def __init__(self, treatment_repo: TreatmentRepository):
        self.treatment_repo = treatment_repo

    async def create_treatment(self, treatment_data: Dict) -> Treatment:
        """Create a new treatment."""
        treatment = Treatment.create(
            name=treatment_data["name"],
            description=treatment_data["description"],
            category=treatment_data["category"],
            effectiveness_score=treatment_data["effectiveness_score"],
            side_effects=treatment_data.get("side_effects", []),
            contraindications=treatment_data.get("contraindications", []),
        )
        await self.treatment_repo.save(treatment)
        return treatment

    async def get_treatments_by_category(self, category: str) -> List[Treatment]:
        """Get treatments by category."""
        return await self.treatment_repo.find_by_category(category)

    async def get_all_treatments(self) -> List[Treatment]:
        """Get all treatments."""
        return await self.treatment_repo.find_all()


# Dependency injection functions
async def get_recommendation_service() -> AsyncGenerator[HealthcareRecommendationService, None]:
    """Get healthcare recommendation service with dependencies."""
    async with get_db_session() as session:
        patient_repo = SQLAlchemyPatientRepository(session)
        treatment_repo = SQLAlchemyTreatmentRepository(session)
        recommendation_repo = SQLAlchemyRecommendationRepository(session)
        prediction_log_repo = SQLAlchemyPredictionLogRepository(session)
        ml_engine = MLEngine()
        await ml_engine.load_models()

        yield HealthcareRecommendationService(
            patient_repo,
            treatment_repo,
            recommendation_repo,
            prediction_log_repo,
            ml_engine,
        )


async def get_treatment_service() -> AsyncGenerator[TreatmentManagementService, None]:
    """Get treatment management service."""
    async with get_db_session() as session:
        treatment_repo = SQLAlchemyTreatmentRepository(session)
        yield TreatmentManagementService(treatment_repo)
