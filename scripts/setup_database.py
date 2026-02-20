"""
Database migration script for setting up initial data.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path so we can import src
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.domain.entities import ModelRegistry, Treatment
from src.infrastructure.database.repositories import (
    SQLAlchemyModelRegistryRepository,
    SQLAlchemyTreatmentRepository,
)
from src.infrastructure.database.session import create_tables, get_db_session


async def setup_database():
    """Setup database with initial data."""
    print("Setting up database...")

    # Create tables
    print("Creating database tables...")
    await create_tables()
    print("Tables created successfully")

    # Setup initial treatments
    print("Setting up initial treatments...")
    treatments = [
        Treatment.create(
            name="Lisinopril",
            description="ACE inhibitor for hypertension and heart failure",
            category="cardiovascular",
            effectiveness_score=0.85,
            side_effects=["cough", "dizziness", "headache"],
            contraindications=["pregnancy", "angioedema_history"],
        ),
        Treatment.create(
            name="Metformin",
            description="First-line treatment for type 2 diabetes",
            category="endocrinology",
            effectiveness_score=0.82,
            side_effects=["gastrointestinal_issues", "vitamin_b12_deficiency"],
            contraindications=["renal_impairment", "metabolic_acidosis"],
        ),
        Treatment.create(
            name="Atorvastatin",
            description="Statin for cholesterol management",
            category="cardiovascular",
            effectiveness_score=0.83,
            side_effects=["muscle_pain", "liver_enzyme_elevation"],
            contraindications=["active_liver_disease", "pregnancy"],
        ),
        Treatment.create(
            name="Omeprazole",
            description="Proton pump inhibitor for acid reflux",
            category="gastroenterology",
            effectiveness_score=0.78,
            side_effects=["headache", "abdominal_pain"],
            contraindications=["clopidogrel_use"],
        ),
        Treatment.create(
            name="Sertraline",
            description="SSRI antidepressant",
            category="psychiatry",
            effectiveness_score=0.75,
            side_effects=["nausea", "insomnia", "sexual_dysfunction"],
            contraindications=["MAOI_concurrent_use", "pregnancy"],
        ),
        Treatment.create(
            name="Amoxicillin",
            description="Broad-spectrum antibiotic",
            category="infectious_disease",
            effectiveness_score=0.80,
            side_effects=["diarrhea", "rash"],
            contraindications=["penicillin_allergy"],
        ),
        Treatment.create(
            name="Ibuprofen",
            description="NSAID for pain and inflammation",
            category="rheumatology",
            effectiveness_score=0.72,
            side_effects=["gastric_irritation", "renal_impairment"],
            contraindications=["peptic_ulcer", "renal_failure"],
        ),
        Treatment.create(
            name="Albuterol",
            description="Bronchodilator for asthma",
            category="pulmonology",
            effectiveness_score=0.82,
            side_effects=["tremor", "tachycardia"],
            contraindications=["heart_arrhythmias"],
        ),
    ]

    async with get_db_session() as session:
        treatment_repo = SQLAlchemyTreatmentRepository(session)

        for treatment in treatments:
            await treatment_repo.save(treatment)
            print(f"  Added treatment: {treatment.name}")

    # Setup initial model registry entries
    print("Setting up model registry...")
    models = [
        ModelRegistry.create(
            name="risk_prediction_model",
            version="1.0.0",
            model_type="gradient_boosting",
            status="experimental",
            metrics={"accuracy": 0.0, "auc": 0.0},  # Will be updated after training
        ),
        ModelRegistry.create(
            name="causal_inference_model",
            version="1.0.0",
            model_type="uplift_modeling",
            status="experimental",
            metrics={"ate": 0.0, "auuc": 0.0},
        ),
        ModelRegistry.create(
            name="treatment_ranking_model",
            version="1.0.0",
            model_type="gradient_boosting",
            status="experimental",
            metrics={"ndcg": 0.0, "precision": 0.0},
        ),
    ]

    async with get_db_session() as session:
        model_repo = SQLAlchemyModelRegistryRepository(session)

        for model in models:
            await model_repo.save(model)
            print(f"  Added model: {model.name} v{model.version}")

    print("Database setup completed successfully.")


async def main():
    """Main setup function."""
    try:
        await setup_database()
    except Exception as e:
        print(f"Database setup failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
