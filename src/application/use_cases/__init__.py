"""
Use cases implementing application workflows.
"""

from typing import Dict, List, Optional
from uuid import UUID

from ..services import HealthcareRecommendationService, TreatmentManagementService


class CreatePatientUseCase:
    """Use case for creating patients."""

    def __init__(self, recommendation_service: HealthcareRecommendationService):
        self.recommendation_service = recommendation_service

    async def execute(self, patient_data: Dict) -> Dict:
        """Execute patient creation."""
        patient = await self.recommendation_service.create_patient(patient_data)
        return {
            "id": str(patient.id),
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "created_at": patient.created_at.isoformat(),
        }


class GenerateRecommendationUseCase:
    """Use case for generating treatment recommendations."""

    def __init__(self, recommendation_service: HealthcareRecommendationService):
        self.recommendation_service = recommendation_service

    async def execute(self, patient_id: UUID) -> Optional[Dict]:
        """Execute recommendation generation."""
        recommendation = await self.recommendation_service.generate_recommendation(patient_id)
        if not recommendation:
            return None

        return {
            "id": str(recommendation.id),
            "patient_id": str(recommendation.patient_id),
            "treatment_id": str(recommendation.treatment_id),
            "risk_score": recommendation.risk_score,
            "confidence_score": recommendation.confidence_score,
            "causal_effect_estimate": recommendation.causal_effect_estimate,
            "ranking_score": recommendation.ranking_score,
            "clinical_reasoning": recommendation.clinical_reasoning,
            "alternative_treatments": recommendation.alternative_treatments,
            "created_at": recommendation.created_at.isoformat(),
        }


class GetPatientRecommendationsUseCase:
    """Use case for retrieving patient recommendations."""

    def __init__(self, recommendation_service: HealthcareRecommendationService):
        self.recommendation_service = recommendation_service

    async def execute(self, patient_id: UUID) -> List[Dict]:
        """Execute recommendation retrieval."""
        recommendations = await self.recommendation_service.get_patient_recommendations(patient_id)
        return [
            {
                "id": str(rec.id),
                "patient_id": str(rec.patient_id),
                "treatment_id": str(rec.treatment_id),
                "risk_score": rec.risk_score,
                "confidence_score": rec.confidence_score,
                "causal_effect_estimate": rec.causal_effect_estimate,
                "ranking_score": rec.ranking_score,
                "clinical_reasoning": rec.clinical_reasoning,
                "alternative_treatments": rec.alternative_treatments,
                "created_at": rec.created_at.isoformat(),
            }
            for rec in recommendations
        ]


class GetPredictionExplanationUseCase:
    """Use case for getting prediction explanations."""

    def __init__(self, recommendation_service: HealthcareRecommendationService):
        self.recommendation_service = recommendation_service

    async def execute(self, patient_id: UUID) -> Dict[str, float]:
        """Execute explanation retrieval."""
        return await self.recommendation_service.get_explanation(patient_id)


class CreateTreatmentUseCase:
    """Use case for creating treatments."""

    def __init__(self, treatment_service: TreatmentManagementService):
        self.treatment_service = treatment_service

    async def execute(self, treatment_data: Dict) -> Dict:
        """Execute treatment creation."""
        treatment = await self.treatment_service.create_treatment(treatment_data)
        return {
            "id": str(treatment.id),
            "name": treatment.name,
            "description": treatment.description,
            "category": treatment.category,
            "effectiveness_score": treatment.effectiveness_score,
            "side_effects": treatment.side_effects,
            "contraindications": treatment.contraindications,
            "created_at": treatment.created_at.isoformat(),
        }


class GetTreatmentsUseCase:
    """Use case for retrieving treatments."""

    def __init__(self, treatment_service: TreatmentManagementService):
        self.treatment_service = treatment_service

    async def execute(self, category: Optional[str] = None) -> List[Dict]:
        """Execute treatment retrieval."""
        if category:
            treatments = await self.treatment_service.get_treatments_by_category(category)
        else:
            treatments = await self.treatment_service.get_all_treatments()

        return [
            {
                "id": str(t.id),
                "name": t.name,
                "description": t.description,
                "category": t.category,
                "effectiveness_score": t.effectiveness_score,
                "side_effects": t.side_effects,
                "contraindications": t.contraindications,
            }
            for t in treatments
        ]
