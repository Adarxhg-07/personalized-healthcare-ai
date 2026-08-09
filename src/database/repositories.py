"""
Concrete repository implementations using SQLAlchemy.
"""

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from src.models.entities import ModelRegistry, Patient, PredictionLog, Recommendation, Treatment
from src.models.repository_interfaces import (
    ModelRegistryRepository,
    PatientRepository,
    PredictionLogRepository,
    RecommendationRepository,
    TreatmentRepository,
)
from src.database.db_models import (
    ModelRegistryModel,
    PatientModel,
    PredictionLogModel,
    RecommendationModel,
    TreatmentModel,
)


class SQLAlchemyPatientRepository(PatientRepository):
    """SQLAlchemy implementation of PatientRepository."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, patient: Patient) -> None:
        model = PatientModel(
            id=str(patient.id),
            name=patient.name,
            age=patient.age,
            gender=patient.gender,
            medical_history=patient.medical_history,
            current_symptoms=patient.current_symptoms,
            vital_signs=patient.vital_signs,
            lab_results=patient.lab_results,
            risk_factors=patient.risk_factors,
            created_at=patient.created_at,
            updated_at=patient.updated_at,
        )
        self.session.add(model)
        await self.session.commit()

    async def find_by_id(self, patient_id: UUID) -> Optional[Patient]:
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == str(patient_id))
        )
        model = result.scalar_one_or_none()
        if model:
            return Patient(
                id=UUID(model.id),
                name=model.name,
                age=model.age,
                gender=model.gender,
                medical_history=model.medical_history,
                current_symptoms=model.current_symptoms,
                vital_signs=model.vital_signs,
                lab_results=model.lab_results,
                risk_factors=model.risk_factors,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
        return None

    async def find_all(self) -> List[Patient]:
        result = await self.session.execute(select(PatientModel))
        models = result.scalars().all()
        return [
            Patient(
                id=UUID(model.id),
                name=model.name,
                age=model.age,
                gender=model.gender,
                medical_history=model.medical_history,
                current_symptoms=model.current_symptoms,
                vital_signs=model.vital_signs,
                lab_results=model.lab_results,
                risk_factors=model.risk_factors,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
            for model in models
        ]

    async def update(self, patient: Patient) -> None:
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == str(patient.id))
        )
        model = result.scalar_one_or_none()
        if model:
            model.name = patient.name
            model.age = patient.age
            model.gender = patient.gender
            model.medical_history = patient.medical_history
            model.current_symptoms = patient.current_symptoms
            model.vital_signs = patient.vital_signs
            model.lab_results = patient.lab_results
            model.risk_factors = patient.risk_factors
            model.updated_at = patient.updated_at
            await self.session.commit()

    async def delete(self, patient_id: UUID) -> None:
        result = await self.session.execute(
            select(PatientModel).where(PatientModel.id == str(patient_id))
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()


class SQLAlchemyTreatmentRepository(TreatmentRepository):
    """SQLAlchemy implementation of TreatmentRepository."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, treatment: Treatment) -> None:
        model = TreatmentModel(
            id=str(treatment.id),
            name=treatment.name,
            description=treatment.description,
            category=treatment.category,
            effectiveness_score=treatment.effectiveness_score,
            side_effects=treatment.side_effects,
            contraindications=treatment.contraindications,
            created_at=treatment.created_at,
            updated_at=treatment.updated_at,
        )
        self.session.add(model)
        await self.session.commit()

    async def find_by_id(self, treatment_id: UUID) -> Optional[Treatment]:
        result = await self.session.execute(
            select(TreatmentModel).where(TreatmentModel.id == str(treatment_id))
        )
        model = result.scalar_one_or_none()
        if model:
            return Treatment(
                id=UUID(model.id),
                name=model.name,
                description=model.description,
                category=model.category,
                effectiveness_score=model.effectiveness_score,
                side_effects=model.side_effects,
                contraindications=model.contraindications,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
        return None

    async def find_by_category(self, category: str) -> List[Treatment]:
        result = await self.session.execute(
            select(TreatmentModel).where(TreatmentModel.category == category)
        )
        models = result.scalars().all()
        return [
            Treatment(
                id=UUID(model.id),
                name=model.name,
                description=model.description,
                category=model.category,
                effectiveness_score=model.effectiveness_score,
                side_effects=model.side_effects,
                contraindications=model.contraindications,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
            for model in models
        ]

    async def find_all(self) -> List[Treatment]:
        result = await self.session.execute(select(TreatmentModel))
        models = result.scalars().all()
        return [
            Treatment(
                id=UUID(model.id),
                name=model.name,
                description=model.description,
                category=model.category,
                effectiveness_score=model.effectiveness_score,
                side_effects=model.side_effects,
                contraindications=model.contraindications,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
            for model in models
        ]

    async def update(self, treatment: Treatment) -> None:
        result = await self.session.execute(
            select(TreatmentModel).where(TreatmentModel.id == str(treatment.id))
        )
        model = result.scalar_one_or_none()
        if model:
            model.name = treatment.name
            model.description = treatment.description
            model.category = treatment.category
            model.effectiveness_score = treatment.effectiveness_score
            model.side_effects = treatment.side_effects
            model.contraindications = treatment.contraindications
            model.updated_at = treatment.updated_at
            await self.session.commit()

    async def delete(self, treatment_id: UUID) -> None:
        result = await self.session.execute(
            select(TreatmentModel).where(TreatmentModel.id == str(treatment_id))
        )
        model = result.scalar_one_or_none()
        if model:
            await self.session.delete(model)
            await self.session.commit()


class SQLAlchemyRecommendationRepository(RecommendationRepository):
    """SQLAlchemy implementation of RecommendationRepository."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, recommendation: Recommendation) -> None:
        model = RecommendationModel(
            id=str(recommendation.id),
            patient_id=str(recommendation.patient_id),
            treatment_id=str(recommendation.treatment_id),
            risk_score=recommendation.risk_score,
            confidence_score=recommendation.confidence_score,
            causal_effect_estimate=recommendation.causal_effect_estimate,
            ranking_score=recommendation.ranking_score,
            clinical_reasoning=recommendation.clinical_reasoning,
            alternative_treatments=recommendation.alternative_treatments,
            created_at=recommendation.created_at,
        )
        self.session.add(model)
        await self.session.commit()

    async def find_by_patient_id(self, patient_id: UUID) -> List[Recommendation]:
        result = await self.session.execute(
            select(RecommendationModel)
            .where(RecommendationModel.patient_id == str(patient_id))
            .options(selectinload(RecommendationModel.treatment))
        )
        models = result.scalars().all()
        return [
            Recommendation(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                treatment_id=UUID(model.treatment_id),
                risk_score=model.risk_score,
                confidence_score=model.confidence_score,
                causal_effect_estimate=model.causal_effect_estimate,
                ranking_score=model.ranking_score,
                clinical_reasoning=model.clinical_reasoning,
                alternative_treatments=model.alternative_treatments,
                created_at=model.created_at,
            )
            for model in models
        ]

    async def find_by_id(self, recommendation_id: UUID) -> Optional[Recommendation]:
        result = await self.session.execute(
            select(RecommendationModel).where(RecommendationModel.id == str(recommendation_id))
        )
        model = result.scalar_one_or_none()
        if model:
            return Recommendation(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                treatment_id=UUID(model.treatment_id),
                risk_score=model.risk_score,
                confidence_score=model.confidence_score,
                causal_effect_estimate=model.causal_effect_estimate,
                ranking_score=model.ranking_score,
                clinical_reasoning=model.clinical_reasoning,
                alternative_treatments=model.alternative_treatments,
                created_at=model.created_at,
            )
        return None

    async def find_recent(self, limit: int = 10) -> List[Recommendation]:
        result = await self.session.execute(
            select(RecommendationModel).order_by(RecommendationModel.created_at.desc()).limit(limit)
        )
        models = result.scalars().all()
        return [
            Recommendation(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                treatment_id=UUID(model.treatment_id),
                risk_score=model.risk_score,
                confidence_score=model.confidence_score,
                causal_effect_estimate=model.causal_effect_estimate,
                ranking_score=model.ranking_score,
                clinical_reasoning=model.clinical_reasoning,
                alternative_treatments=model.alternative_treatments,
                created_at=model.created_at,
            )
            for model in models
        ]


class SQLAlchemyPredictionLogRepository(PredictionLogRepository):
    """SQLAlchemy implementation of PredictionLogRepository."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, prediction_log: PredictionLog) -> None:
        model = PredictionLogModel(
            id=str(prediction_log.id),
            patient_id=str(prediction_log.patient_id),
            model_version=prediction_log.model_version,
            input_features=prediction_log.input_features,
            predictions=prediction_log.predictions,
            explanations=prediction_log.explanations,
            timestamp=prediction_log.timestamp,
        )
        self.session.add(model)
        await self.session.commit()

    async def find_by_patient_id(self, patient_id: UUID) -> List[PredictionLog]:
        result = await self.session.execute(
            select(PredictionLogModel).where(PredictionLogModel.patient_id == str(patient_id))
        )
        models = result.scalars().all()
        return [
            PredictionLog(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                model_version=model.model_version,
                input_features=model.input_features,
                predictions=model.predictions,
                explanations=model.explanations,
                timestamp=model.timestamp,
            )
            for model in models
        ]

    async def find_by_model_version(self, model_version: str) -> List[PredictionLog]:
        result = await self.session.execute(
            select(PredictionLogModel).where(PredictionLogModel.model_version == model_version)
        )
        models = result.scalars().all()
        return [
            PredictionLog(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                model_version=model.model_version,
                input_features=model.input_features,
                predictions=model.predictions,
                explanations=model.explanations,
                timestamp=model.timestamp,
            )
            for model in models
        ]

    async def find_recent(self, limit: int = 100) -> List[PredictionLog]:
        result = await self.session.execute(
            select(PredictionLogModel).order_by(PredictionLogModel.timestamp.desc()).limit(limit)
        )
        models = result.scalars().all()
        return [
            PredictionLog(
                id=UUID(model.id),
                patient_id=UUID(model.patient_id),
                model_version=model.model_version,
                input_features=model.input_features,
                predictions=model.predictions,
                explanations=model.explanations,
                timestamp=model.timestamp,
            )
            for model in models
        ]


class SQLAlchemyModelRegistryRepository(ModelRegistryRepository):
    """SQLAlchemy implementation of ModelRegistryRepository."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, model: ModelRegistry) -> None:
        model_entry = ModelRegistryModel(
            id=str(model.id),
            name=model.name,
            version=model.version,
            model_type=model.model_type,
            status=model.status,
            metrics=model.metrics,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
        self.session.add(model_entry)
        await self.session.commit()

    async def find_by_name_and_version(self, name: str, version: str) -> Optional[ModelRegistry]:
        result = await self.session.execute(
            select(ModelRegistryModel).where(
                ModelRegistryModel.name == name, ModelRegistryModel.version == version
            )
        )
        model = result.scalar_one_or_none()
        if model:
            return ModelRegistry(
                id=UUID(model.id),
                name=model.name,
                version=model.version,
                model_type=model.model_type,
                status=model.status,
                metrics=model.metrics,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
        return None

    async def find_active_models(self) -> List[ModelRegistry]:
        result = await self.session.execute(
            select(ModelRegistryModel).where(ModelRegistryModel.status == "active")
        )
        models = result.scalars().all()
        return [
            ModelRegistry(
                id=UUID(model.id),
                name=model.name,
                version=model.version,
                model_type=model.model_type,
                status=model.status,
                metrics=model.metrics,
                created_at=model.created_at,
                updated_at=model.updated_at,
            )
            for model in models
        ]

    async def update_status(self, model_id: UUID, status: str) -> None:
        result = await self.session.execute(
            select(ModelRegistryModel).where(ModelRegistryModel.id == str(model_id))
        )
        model = result.scalar_one_or_none()
        if model:
            model.status = status
            model.updated_at = datetime.now(timezone.utc)
            await self.session.commit()
