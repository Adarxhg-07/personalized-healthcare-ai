"""
API router for treatment operations.
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from src.api.v1.schemas import ErrorResponse, TreatmentCreateRequest, TreatmentResponse
from src.application.services import get_treatment_service
from src.application.use_cases import CreateTreatmentUseCase, GetTreatmentsUseCase

router = APIRouter(prefix="/treatments", tags=["treatments"])
logger = logging.getLogger(__name__)


@router.post(
    "",
    response_model=TreatmentResponse,
    summary="Create a new treatment",
    responses={
        201: {"description": "Treatment created successfully"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
async def create_treatment(
    request: TreatmentCreateRequest,
    service=Depends(get_treatment_service),
) -> TreatmentResponse:
    """Create a new treatment option."""
    try:
        use_case = CreateTreatmentUseCase(service)
        result = await use_case.execute(request.model_dump())
        return TreatmentResponse(**result)
    except Exception as e:
        logger.exception("Failed to create treatment", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to create treatment")


@router.get(
    "",
    response_model=List[TreatmentResponse],
    summary="Get treatments",
    responses={
        200: {"description": "Treatments retrieved successfully"},
    },
)
async def get_treatments(
    category: Optional[str] = Query(None, description="Filter by treatment category"),
    service=Depends(get_treatment_service),
) -> List[TreatmentResponse]:
    """Get all treatments or filter by category."""
    try:
        use_case = GetTreatmentsUseCase(service)
        results = await use_case.execute(category)
        return [TreatmentResponse(**result) for result in results]
    except Exception as e:
        logger.exception("Failed to get treatments", extra={"category": category, "error": str(e)})
        raise HTTPException(status_code=500, detail="Failed to get treatments")
