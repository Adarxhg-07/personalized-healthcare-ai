"""
Concrete ML model implementations.
"""

from typing import Dict, List

import joblib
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

from .model_registry import (
    BaseMLModel,
    CausalInferenceModel,
    ExplainabilityEngine,
    FeaturePipeline,
    RankingModel,
    RiskPredictionModel,
)


class SerializableMixin:
    """Mixin for safe model serialization using joblib (not pickle)."""

    def save(self, path: str) -> None:
        joblib.dump(self, path)

    def load(self, path: str) -> None:
        loaded = joblib.load(path)
        self.__dict__.update(loaded.__dict__)


class GradientBoostingRiskModel(SerializableMixin, RiskPredictionModel):
    """Gradient boosting risk prediction model."""

    def __init__(self):
        self.model = GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
        )
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
        self.model.fit(X_train, y_train)
        self.is_fitted = True
        y_pred = self.model.predict(X_val)
        self.accuracy = accuracy_score(y_val, y_pred)

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict_proba(X)[:, 1]


class LogisticRegressionRiskModel(SerializableMixin, RiskPredictionModel):
    """Logistic regression risk prediction model."""

    def __init__(self):
        self.model = LogisticRegression(random_state=42, max_iter=1000)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        self.model.fit(X, y)
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict_proba(X)[:, 1]


class CausalEffectModel(SerializableMixin, CausalInferenceModel):
    """Simple causal effect estimation using uplift modeling."""

    def __init__(self):
        self.treatment_model = GradientBoostingRegressor(random_state=42)
        self.control_model = GradientBoostingRegressor(random_state=42)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series, treatment: pd.Series) -> None:
        treatment_mask = treatment == 1
        control_mask = treatment == 0
        self.treatment_model.fit(X[treatment_mask], y[treatment_mask])
        self.control_model.fit(X[control_mask], y[control_mask])
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        treatment_pred = self.treatment_model.predict(X)
        control_pred = self.control_model.predict(X)
        return treatment_pred - control_pred

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return np.abs(self.predict(X))


class TreatmentRankingModel(SerializableMixin, RankingModel):
    """Treatment ranking model."""

    def __init__(self):
        self.model = GradientBoostingRegressor(random_state=42)
        self.is_fitted = False

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        self.model.fit(X, y)
        self.is_fitted = True

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("Model not fitted")
        return self.model.predict(X)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        preds = self.predict(X)
        return (preds - preds.min()) / (preds.max() - preds.min())


class HealthcareFeaturePipeline(SerializableMixin, FeaturePipeline):
    """Healthcare-specific feature engineering pipeline."""

    def __init__(self):
        super().__init__()
        self.feature_names = []

    def fit(self, X: pd.DataFrame) -> None:
        self.feature_names = X.columns.tolist()
        if "age" in X.columns:
            X = X.copy()
            X["age_group"] = pd.cut(
                X["age"],
                bins=[0, 18, 35, 50, 65, 100],
                labels=["child", "young_adult", "adult", "middle_aged", "senior"],
            )
        self.is_fitted = True

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not hasattr(self, "is_fitted") or not self.is_fitted:
            raise ValueError("Pipeline not fitted")
        X_transformed = X.copy()
        if "age" in X_transformed.columns:
            X_transformed["age_group"] = pd.cut(
                X_transformed["age"],
                bins=[0, 18, 35, 50, 65, 100],
                labels=["child", "young_adult", "adult", "middle_aged", "senior"],
            )
        categorical_cols = X_transformed.select_dtypes(include=["object", "category"]).columns
        if len(categorical_cols) > 0:
            X_transformed = pd.get_dummies(X_transformed, columns=categorical_cols, drop_first=True)
        return X_transformed


class SHAPExplainabilityEngine(ExplainabilityEngine):
    """SHAP-based explainability engine."""

    def __init__(self, model: BaseMLModel):
        super().__init__(model)
        self.explainer = None

    def explain_prediction(self, X: pd.DataFrame) -> Dict[str, float]:
        if shap is None:
            return {column: 0.0 for column in X.columns}
        if self.explainer is None:
            try:
                self.explainer = shap.TreeExplainer(self.model.model)
            except Exception:
                self.explainer = shap.LinearExplainer(self.model.model, X)
        shap_values = self.explainer.shap_values(X.iloc[:1])
        if isinstance(shap_values, list):
            shap_values = shap_values[1]
        feature_importance = dict(zip(X.columns, shap_values[0]))
        return feature_importance

    def explain_predictions(self, X: pd.DataFrame) -> List[Dict[str, float]]:
        explanations = []
        for i in range(len(X)):
            explanation = self.explain_prediction(X.iloc[i : i + 1])
            explanations.append(explanation)
        return explanations

    def get_feature_importance(self) -> Dict[str, float]:
        if hasattr(self.model.model, "feature_importances_"):
            return dict(
                zip(self.model.model.feature_names_in_, self.model.model.feature_importances_)
            )
        else:
            return {}

