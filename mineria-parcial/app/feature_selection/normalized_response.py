"""Normalized response structure for all feature selection techniques."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum


class InputType(str, Enum):
    """Input feature types."""
    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"
    MIXED = "mixed"


class TargetType(str, Enum):
    """Target variable types."""
    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"


class TaskType(str, Enum):
    """Machine learning task types."""
    REGRESSION = "regression"
    CLASSIFICATION = "classification"


class SelectionType(str, Enum):
    """Feature selection method types."""
    FILTER = "filter"
    WRAPPER = "wrapper"
    EMBEDDED = "embedded"


class ScoreType(str, Enum):
    """Types of scores returned by algorithms."""
    COEFFICIENT = "coefficient"           # LASSO, linear models
    IMPORTANCE = "importance"             # Tree-based
    GAIN = "gain"                         # XGBoost (improvement)
    WEIGHT = "weight"                     # XGBoost (frequency)
    COVER = "cover"                       # XGBoost (samples)
    CORRELATION = "correlation"           # Pearson, etc
    MUTUAL_INFORMATION = "mutual_information"  # MI scores
    RELIEFF_SCORE = "relieff_score"       # ReliefF
    RANKING = "ranking"                   # RFE, ordinal


class FeatureRank(BaseModel):
    """Individual feature in ranking."""
    feature: str
    raw_score: float = Field(..., description="Original algorithm score (preserves sign)")
    normalized_score: float = Field(..., description="Normalized for visualization [0, 1]")
    rank: int = Field(..., description="Position in ranking (1=best)")
    selected: bool = Field(..., description="Whether feature is in final selection")


class ExecutionMetadata(BaseModel):
    """Execution metadata."""
    algorithm_params: Dict[str, Any] = Field(default_factory=dict)
    execution_time_ms: float = 0.0
    warnings: List[str] = Field(default_factory=list)
    method_requested: Optional[str] = None
    method_executed: Optional[str] = None


class NormalizedFeatureSelectionResponse(BaseModel):
    """Standard response format for all feature selection techniques."""
    method: str = Field(..., description="Technique ID (e.g., 'lasso', 'random_forest_classifier')")
    input_type: InputType = Field(..., description="Type of input features")
    target_type: TargetType = Field(..., description="Type of target variable")
    task_type: TaskType = Field(..., description="ML task type")
    selection_type: SelectionType = Field(..., description="Selection method type")
    score_type: ScoreType = Field(..., description="Type of scores returned")

    ranking: List[FeatureRank] = Field(..., description="All features with scores and ranks")
    selected_features: List[str] = Field(..., description="Top-K selected features")
    reduced_dataset_columns: List[str] = Field(..., description="Selected features + target")

    metadata: ExecutionMetadata = Field(default_factory=ExecutionMetadata)

    class Config:
        json_schema_extra = {
            "example": {
                "method": "lasso",
                "input_type": "numerical",
                "target_type": "numerical",
                "task_type": "regression",
                "selection_type": "embedded",
                "score_type": "coefficient",
                "ranking": [
                    {
                        "feature": "income",
                        "raw_score": -0.82,
                        "normalized_score": 1.0,
                        "rank": 1,
                        "selected": True
                    }
                ],
                "selected_features": ["income", "age"],
                "reduced_dataset_columns": ["income", "age", "target"],
                "metadata": {
                    "algorithm_params": {"alpha": 0.01},
                    "execution_time_ms": 120,
                    "warnings": []
                }
            }
        }
