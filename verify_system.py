"""
System verification script for local validation.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent
load_dotenv(PROJECT_ROOT / ".env")


def test_imports() -> bool:
    """Verify all critical modules can be imported."""
    print("[1/4] Testing imports...")
    try:
        from src.api.v1.schemas import PatientCreateRequest, PatientResponse  # noqa: F401
        from src.application.services import HealthcareRecommendationService  # noqa: F401
        from src.application.use_cases import CreatePatientUseCase  # noqa: F401
        from src.core.config import settings  # noqa: F401
        from src.core.exceptions import HealthcareAIException  # noqa: F401
        from src.domain.entities import Patient, Recommendation, Treatment  # noqa: F401
        from src.domain.value_objects import ConfidenceScore, RiskScore  # noqa: F401
        from src.infrastructure.database.models import PatientModel, TreatmentModel  # noqa: F401
        from src.ml_engine.engine import MLEngine  # noqa: F401

        print("PASS imports")
        return True
    except Exception as exc:
        print(f"FAIL imports: {exc}")
        return False


def test_config() -> bool:
    """Verify configuration values are usable."""
    print("[2/4] Testing configuration...")
    try:
        from src.core.config import settings

        print(f"Database URL: {settings.database_url}")
        print(f"API: {settings.api_host}:{settings.api_port}")
        print(f"Models path: {settings.model_path}")
        print("PASS configuration")
        return True
    except Exception as exc:
        print(f"FAIL configuration: {exc}")
        return False


def test_domain_entities() -> bool:
    """Verify domain entities can be instantiated."""
    print("[3/4] Testing domain entities...")
    try:
        from src.domain.entities import Patient, Treatment

        patient = Patient.create(
            name="Test Patient",
            age=30,
            gender="male",
            medical_history=["diabetes"],
            current_symptoms=["fatigue"],
            vital_signs={"heart_rate": 75},
            lab_results={"glucose": 120},
            risk_factors=["smoking"],
        )

        treatment = Treatment.create(
            name="Test Treatment",
            description="Test treatment description",
            category="cardiovascular",
            effectiveness_score=0.8,
            side_effects=["nausea"],
            contraindications=["pregnancy"],
        )

        print(f"Patient: {patient.id}")
        print(f"Treatment: {treatment.id}")
        print("PASS domain entities")
        return True
    except Exception as exc:
        print(f"FAIL domain entities: {exc}")
        return False


def test_ml_engine() -> bool:
    """Verify ML engine initializes without crashing."""
    print("[4/4] Testing ML engine...")
    try:
        from src.core.config import settings
        from src.ml_engine.engine import MLEngine

        os.makedirs(settings.model_path, exist_ok=True)
        ml_engine = MLEngine()
        print(f"ML engine initialized: {ml_engine.__class__.__name__}")
        print("PASS ML engine")
        return True
    except Exception as exc:
        print(f"FAIL ML engine: {exc}")
        return False


def main() -> bool:
    """Run the full verification suite."""
    print("Starting system verification")
    tests = [test_imports, test_config, test_domain_entities, test_ml_engine]

    passed = 0
    for test in tests:
        if test():
            passed += 1
        print()

    total = len(tests)
    print(f"Verification Results: {passed}/{total} tests passed")
    if passed == total:
        print("All systems operational.")
        return True

    print("Some checks failed. Review output above.")
    return False


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
