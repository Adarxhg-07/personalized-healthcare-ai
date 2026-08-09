"""
ML model interfaces and base classes.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional

import numpy as np
import pandas as pd


class BaseMLModel(ABC):
    """Abstract base class for ML models."""

    @abstractmethod
    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        pass

    @abstractmethod
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        pass

    @abstractmethod
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        pass

    @abstractmethod
    def save(self, path: str) -> None:
        pass

    @abstractmethod
    def load(self, path: str) -> None:
        pass


class RiskPredictionModel(BaseMLModel):
    """Risk prediction model interface."""

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        pass

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def save(self, path: str) -> None:
        pass

    def load(self, path: str) -> None:
        pass


class CausalInferenceModel(BaseMLModel):
    """Causal inference model interface."""

    def fit(self, X: pd.DataFrame, y: pd.Series, treatment: pd.Series) -> None:
        pass

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def save(self, path: str) -> None:
        pass

    def load(self, path: str) -> None:
        pass


class RankingModel(BaseMLModel):
    """Ranking model interface."""

    def fit(self, X: pd.DataFrame, y: pd.Series) -> None:
        pass

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        pass

    def save(self, path: str) -> None:
        pass

    def load(self, path: str) -> None:
        pass


class FeaturePipeline:
    """Feature engineering pipeline."""

    def __init__(self):
        self.pipeline = None

    def fit(self, X: pd.DataFrame) -> None:
        pass

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        return X

    def fit_transform(self, X: pd.DataFrame) -> pd.DataFrame:
        self.fit(X)
        return self.transform(X)

    def save(self, path: str) -> None:
        pass

    def load(self, path: str) -> None:
        pass


class ExplainabilityEngine:
    """Model explainability engine."""

    def __init__(self, model: BaseMLModel):
        self.model = model
        self.explainer = None

    def explain_prediction(self, X: pd.DataFrame) -> Dict[str, float]:
        pass

    def explain_predictions(self, X: pd.DataFrame) -> List[Dict[str, float]]:
        pass

    def get_feature_importance(self) -> Dict[str, float]:
        pass
