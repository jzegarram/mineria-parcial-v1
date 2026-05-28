"""Utilidades compartidas para feature selection."""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_squared_error, r2_score
)
from typing import Dict, Tuple, List, Any


def encode_categorical(data: pd.DataFrame) -> pd.DataFrame:
    """Encode categorical columns with LabelEncoder."""
    data = data.copy()
    for col in data.select_dtypes(include=['object']).columns:
        le = LabelEncoder()
        data[col] = le.fit_transform(data[col].astype(str))
    return data


def prepare_data(df: pd.DataFrame, target_col: str) -> Tuple[pd.DataFrame, pd.Series, List[str], List[str]]:
    """
    Prepare data for feature selection.

    Returns:
        - X: Features (encoded)
        - y: Target (encoded)
        - feature_names: Original feature names
        - categorical_mask: List of categorical column names
    """
    X = df.drop(columns=[target_col])
    y = df[target_col]

    feature_names = X.columns.tolist()
    categorical_mask = X.select_dtypes(include=['object']).columns.tolist()

    # Encode
    X = encode_categorical(X)
    y_df = pd.DataFrame({target_col: y})
    y = encode_categorical(y_df)[target_col]

    return X, y, feature_names, categorical_mask


def calculate_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate regression metrics."""
    return {
        'mse': float(mean_squared_error(y_true, y_pred)),
        'r2_score': float(r2_score(y_true, y_pred))
    }


def calculate_classification_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate classification metrics."""
    return {
        'accuracy': float(accuracy_score(y_true, y_pred)),
        'precision': float(precision_score(y_true, y_pred, average='weighted', zero_division=0)),
        'recall': float(recall_score(y_true, y_pred, average='weighted', zero_division=0)),
        'f1': float(f1_score(y_true, y_pred, average='weighted', zero_division=0))
    }
