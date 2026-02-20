"""
Concrete ML model implementations.
"""

import pickle
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, mean_squared_error
from sklearn.model_selection import train_test_split

try:
    import shap
except Exception:
    shap = None

from . import (
    BaseMLModel,
    CausalInferenceModel,
    ExplainabilityEngine,
    FeaturePipeline,
    RankingModel,
    RiskPredictionModel,
)


class GradientBoostingRiskModel(RiskPredictionModel):
    """Gradient boosting risk prediction model."""

    def __init__(self):
        self.model = GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
        )
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Fit risk prediction model."""
        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

        self.model.fit(X_train, y_train)
        self.is_fitted = True

        # Calculate metrics
        y_pred = self.model.predict(X_val)
        self.accuracy = accuracy_score(y_val, y_pred)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk scores."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk probabilities."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict_proba(X)[:, 1]

    def save(self, path: str) -> None:
        """Save risk model."""
        with open(path, "wb") as f:
            pickle.dump(self, f)

    def load(self, path: str) -> None:
        """Load risk model."""
        with open(path, "rb") as f:
            loaded_model = pickle.load(f)
            self.__dict__.update(loaded_model.__dict__)


class LogisticRegressionRiskModel(RiskPredictionModel):
    """Logistic regression risk prediction model."""

    def __init__(self):
        self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Fit risk prediction model."""
        self.model.fit(X, y)
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk scores."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict risk probabilities."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict_proba(X)[:, 1]

    def save(self, path: str) -> None:
        """Save risk model."""
        with open(path, "wb") as f:
            pickle.dump(self, f)

    def load(self, path: str) -> None:
        """Load risk model."""
        with open(path, "rb") as f:
            loaded_model = pickle.load(f)
            self.__dict__.update(loaded_model.__dict__)


class CausalEffectModel(CausalInferenceModel):
    """Simple causal effect estimation using uplift modeling."""

    def __init__(self):
        self.treatment_model = GradientBoostingRegressor(random_state=42)
        self.control_model = GradientBoostingRegressor(random_state=42)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series, treatment: pd.Series) -> None:
        """Fit causal inference model."""
        # Fit treatment and control models
        treatment_mask = treatment == 1
        control_mask = treatment == 0

        self.treatment_model.fit(X[treatment_mask], y[treatment_mask])
        self.control_model.fit(X[control_mask], y[control_mask])
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict causal effects (uplift)."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")

        treatment_pred = self.treatment_model.predict(X)
        control_pred = self.control_model.predict(X)
        return treatment_pred - control_pred

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict causal effect probabilities."""
        # For simplicity, return absolute causal effects as probabilities
        return np.abs(self.predict(X))

    def save(self, path: str) -> None:
        """Save causal model."""
        with open(path, "wb") as f:
            pickle.dump(self, f)

    def load(self, path: str) -> None:
        """Load causal model."""
        with open(path, "rb") as f:
            loaded_model = pickle.load(f)
            self.__dict__.update(loaded_model.__dict__)


class TreatmentRankingModel(RankingModel):
    """Treatment ranking model."""

    def __init__(self):
        self.model = GradientBoostingRegressor(random_state=42)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        """Fit ranking model."""
        self.model.fit(X, y)
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Predict rankings."""
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Predict ranking probabilities."""
        # For regression, return normalized predictions as probabilities
        preds = self.predict(X)
        return (preds - preds.min()) / (preds.max() - preds.min())

    def save(self, path: str) -> None:
        """Save ranking model."""
        with open(path, "wb") as f:
            pickle.dump(self, f)

    def load(self, path: str) -> None:
        """Load ranking model."""
        with open(path, "rb") as f:
            loaded_model = pickle.load(f)
            self.__dict__.update(loaded_model.__dict__)


class HealthcareFeaturePipeline(FeaturePipeline):
    """Healthcare-specific feature engineering pipeline."""

    def __init__(self):
        super().__init__()
        self.feature_names = []

    def fit(self, X: pd.DataFrame) -> None:
        """Fit feature pipeline."""
        # Basic feature engineering for healthcare data
        self.feature_names = X.columns.tolist()

        # Add derived features
        if "age" in X.columns:
            X = X.copy()
            X["age_group"] = pd.cut(
                X["age"],
                bins=[0, 18, 35, 50, 65, 100],
                labels=["child", "young_adult", "adult", "middle_aged", "senior"],
            )

        # Store fitted state
        self.is_fitted = True

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Transform features."""
        if not hasattr(self, "is_fitted") or not self.is_fitted:
            raise ValueError("Pipeline not fitted")

        X_transformed = X.copy()

        # Age group categorization
        if "age" in X_transformed.columns:
            X_transformed["age_group"] = pd.cut(
                X_transformed["age"],
                bins=[0, 18, 35, 50, 65, 100],
                labels=["child", "young_adult", "adult", "middle_aged", "senior"],
            )

        # One-hot encode categorical features
        categorical_cols = X_transformed.select_dtypes(include=["object", "category"]).columns
        if len(categorical_cols) > 0:
            X_transformed = pd.get_dummies(X_transformed, columns=categorical_cols, drop_first=True)

        return X_transformed

    def save(self, path: str) -> None:
        """Save pipeline."""
        with open(path, "wb") as f:
            pickle.dump(self, f)

    def load(self, path: str) -> None:
        """Load pipeline."""
        with open(path, "rb") as f:
            loaded_pipeline = pickle.load(f)
            self.__dict__.update(loaded_pipeline.__dict__)


class SHAPExplainabilityEngine(ExplainabilityEngine):
    """SHAP-based explainability engine."""

    def __init__(self, model: BaseMLModel):
        super().__init__(model)
        self.explainer = None

    def explain_prediction(self, X: pd.DataFrame) -> Dict[str, float]:
        """Explain single prediction using SHAP."""
        if shap is None:
            return {column: 0.0 for column in X.columns}

        if self.explainer is None:
            # Create explainer (this would need background data in practice)
            try:
                self.explainer = shap.TreeExplainer(self.model.model)
            except Exception:
                # Fallback for non-tree models
                self.explainer = shap.LinearExplainer(self.model.model, X)

        # Calculate SHAP values
        shap_values = self.explainer.shap_values(X.iloc[:1])

        # Convert to feature importance dict
        if isinstance(shap_values, list):
            shap_values = shap_values[1]  # For binary classification

        feature_importance = dict(zip(X.columns, shap_values[0]))
        return feature_importance

    def explain_predictions(self, X: pd.DataFrame) -> List[Dict[str, float]]:
        """Explain multiple predictions."""
        explanations = []
        for i in range(len(X)):
            explanation = self.explain_prediction(X.iloc[i : i + 1])
            explanations.append(explanation)
        return explanations

    def get_feature_importance(self) -> Dict[str, float]:
        """Get global feature importance."""
        if hasattr(self.model.model, "feature_importances_"):
            return dict(
                zip(self.model.model.feature_names_in_, self.model.model.feature_importances_)
            )
        else:
            return {}
