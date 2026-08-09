"""
API router for patient operations.
"""

import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from src.api.schemas import (
    ErrorResponse,
    ExplanationResponse,
    PatientCreateRequest,
    PatientResponse,
    RecommendationResponse,
)
from src.services import (
    get_recommendation_service,
    CreatePatientUseCase,
    GenerateRecommendationUseCase,
    GetPatientRecommendationsUseCase,
    GetPredictionExplanationUseCase,
)

router = APIRouter(prefix="/patients", tags=["patients"])
logger = logging.getLogger(__name__)


@router.post(
    "",
    response_model=PatientResponse,
    summary="Create a new patient",
    responses={
        201: {"description": "Patient created successfully"},
        400: {"model": ErrorResponse, "description": "Validation error"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def create_patient(
    request: PatientCreateRequest,
    service=Depends(get_recommendation_service),
) -> PatientResponse:
    """Create a new patient with medical data."""
    try:
        logger.info("Creating patient", name=request.name, age=request.age)
        use_case = CreatePatientUseCase(service)
        result = await use_case.execute(request.model_dump())
        logger.info("Patient created successfully", patient_id=result.get("id"))
        return PatientResponse(**result)
    except ValueError as e:
        logger.warning("Validation error creating patient", error=str(e))
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")
    except Exception as e:
        logger.exception("Failed to create patient", error=str(e), error_type=type(e).__name__)
        raise HTTPException(status_code=500, detail="An internal error occurred")


@router.post(
    "/{patient_id}/recommendations",
    response_model=RecommendationResponse,
    summary="Generate treatment recommendation",
    responses={
        200: {"description": "Recommendation generated successfully"},
        404: {"description": "Patient not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def generate_recommendation(
    patient_id: UUID,
    service=Depends(get_recommendation_service),
) -> RecommendationResponse:
    """Generate personalized treatment recommendation for a patient."""
    try:
        use_case = GenerateRecommendationUseCase(service)
        result = await use_case.execute(patient_id)
        if not result:
            raise HTTPException(status_code=404, detail="Patient not found")
        return RecommendationResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(
            "Failed to generate recommendation",
            extra={"patient_id": str(patient_id), "error": str(e)},
        )
        raise HTTPException(status_code=500, detail="Failed to generate recommendation")


@router.get(
    "/{patient_id}/recommendations",
    response_model=List[RecommendationResponse],
    summary="Get patient recommendations",
    responses={
        200: {"description": "Recommendations retrieved successfully"},
        404: {"description": "Patient not found"},
    },
)
async def get_patient_recommendations(
    patient_id: UUID,
    service=Depends(get_recommendation_service),
) -> List[RecommendationResponse]:
    """Get all recommendations for a patient."""
    try:
        use_case = GetPatientRecommendationsUseCase(service)
        results = await use_case.execute(patient_id)
        return [RecommendationResponse(**result) for result in results]
    except Exception as e:
        logger.exception(
            "Failed to get recommendations", extra={"patient_id": str(patient_id), "error": str(e)}
        )
        raise HTTPException(status_code=500, detail="Failed to get recommendations")


@router.get(
    "/{patient_id}/explanation",
    response_model=ExplanationResponse,
    summary="Get prediction explanation",
    responses={
        200: {"description": "Explanation retrieved successfully"},
        404: {"description": "Patient not found"},
    },
)
async def get_prediction_explanation(
    patient_id: UUID,
    service=Depends(get_recommendation_service),
) -> ExplanationResponse:
    """Get feature importance explanation for patient's risk prediction."""
    try:
        use_case = GetPredictionExplanationUseCase(service)
        result = await use_case.execute(patient_id)
        return ExplanationResponse(feature_importance=result)
    except Exception as e:
        logger.exception(
            "Failed to get explanation", extra={"patient_id": str(patient_id), "error": str(e)}
        )
        raise HTTPException(status_code=500, detail="Failed to get explanation")
