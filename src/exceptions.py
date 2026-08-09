"""
Core exceptions for the application.
"""

from typing import Dict, Optional


class HealthcareAIException(Exception):
    """Base exception for Healthcare AI system."""

    def __init__(self, message: str, details: Optional[Dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class PatientNotFoundException(HealthcareAIException):
    """Exception raised when patient is not found."""

    pass


class TreatmentNotFoundException(HealthcareAIException):
    """Exception raised when treatment is not found."""

    pass


class ModelNotTrainedException(HealthcareAIException):
    """Exception raised when ML model is not trained."""

    pass


class InvalidPatientDataException(HealthcareAIException):
    """Exception raised when patient data is invalid."""

    pass


class DatabaseConnectionException(HealthcareAIException):
    """Exception raised when database connection fails."""

    pass


class MLModelException(HealthcareAIException):
    """Exception raised when ML model operation fails."""

    pass
