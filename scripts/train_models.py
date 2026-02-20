"""ML model training script for the Personalized Healthcare AI Recommender."""

import asyncio
import os
import sys

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification

from src.core.config import settings
from src.ml_engine.engine import MLEngine


def generate_synthetic_healthcare_data(n_samples: int = 10000) -> pd.DataFrame:
    """Generate synthetic healthcare data for training."""
    np.random.seed(42)

    X, y = make_classification(
        n_samples=n_samples,
        n_features=20,
        n_informative=15,
        n_redundant=5,
        n_clusters_per_class=1,
        random_state=42,
    )

    feature_names = [
        "age",
        "gender",
        "bmi",
        "blood_pressure_systolic",
        "blood_pressure_diastolic",
        "heart_rate",
        "temperature",
        "oxygen_saturation",
        "glucose",
        "cholesterol",
        "hemoglobin",
        "creatinine",
        "white_blood_cell_count",
        "platelet_count",
        "sodium",
        "potassium",
        "calcium",
        "albumin",
        "bilirubin",
        "alanine_aminotransferase",
    ]

    df = pd.DataFrame(X, columns=feature_names)

    df["age"] = (df["age"] - df["age"].min()) / (df["age"].max() - df["age"].min()) * 80 + 18
    df["gender"] = np.random.choice([0, 1], size=n_samples)
    df["bmi"] = (df["bmi"] - df["bmi"].min()) / (df["bmi"].max() - df["bmi"].min()) * 20 + 18
    df["blood_pressure_systolic"] = (
        df["blood_pressure_systolic"] - df["blood_pressure_systolic"].min()
    ) / (df["blood_pressure_systolic"].max() - df["blood_pressure_systolic"].min()) * 80 + 90
    df["blood_pressure_diastolic"] = (
        df["blood_pressure_diastolic"] - df["blood_pressure_diastolic"].min()
    ) / (df["blood_pressure_diastolic"].max() - df["blood_pressure_diastolic"].min()) * 40 + 60
    df["heart_rate"] = (df["heart_rate"] - df["heart_rate"].min()) / (
        df["heart_rate"].max() - df["heart_rate"].min()
    ) * 60 + 60
    df["temperature"] = (df["temperature"] - df["temperature"].min()) / (
        df["temperature"].max() - df["temperature"].min()
    ) * 4 + 36
    df["oxygen_saturation"] = (df["oxygen_saturation"] - df["oxygen_saturation"].min()) / (
        df["oxygen_saturation"].max() - df["oxygen_saturation"].min()
    ) * 10 + 95
    df["glucose"] = (df["glucose"] - df["glucose"].min()) / (
        df["glucose"].max() - df["glucose"].min()
    ) * 200 + 70
    df["cholesterol"] = (df["cholesterol"] - df["cholesterol"].min()) / (
        df["cholesterol"].max() - df["cholesterol"].min()
    ) * 200 + 150
    df["hemoglobin"] = (df["hemoglobin"] - df["hemoglobin"].min()) / (
        df["hemoglobin"].max() - df["hemoglobin"].min()
    ) * 6 + 12
    df["creatinine"] = (df["creatinine"] - df["creatinine"].min()) / (
        df["creatinine"].max() - df["creatinine"].min()
    ) * 3 + 0.5

    df["target"] = y
    df["treatment"] = np.random.choice([0, 1], size=n_samples, p=[0.7, 0.3])
    df["effectiveness"] = df["target"] * 0.8 + np.random.normal(0, 0.1, n_samples)
    df["patient_id"] = [f"patient_{i}" for i in range(n_samples)]
    return df


async def train_models() -> dict:
    """Train all ML models."""
    print("Starting ML model training...")
    ml_engine = MLEngine()

    print("Generating synthetic healthcare data...")
    training_data = generate_synthetic_healthcare_data(n_samples=5000)
    print(f"Generated {len(training_data)} training samples")
    print(f"Risk distribution: {training_data['target'].value_counts().to_dict()}")
    print(f"Treatment distribution: {training_data['treatment'].value_counts().to_dict()}")

    print("Training ML models...")
    metrics = await ml_engine.train_models(training_data)
    print("Model training completed.")
    print("Training metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value}")

    model_files = [
        settings.feature_pipeline_path,
        settings.risk_model_path,
        settings.causal_model_path,
        settings.ranking_model_path,
    ]
    print("\nModel persistence check:")
    for model_file in model_files:
        exists = os.path.exists(model_file)
        status = "OK" if exists else "MISSING"
        print(f"  {status} {os.path.basename(model_file)}")

    return metrics


async def main() -> None:
    """Main training function."""
    try:
        await train_models()
        print("\nML training pipeline completed successfully.")
    except Exception as exc:
        print(f"\nTraining failed: {str(exc)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
