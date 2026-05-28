"""Pydantic models for API validation and documentation."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime


class VariableType(str, Enum):
    """Variable types for analysis."""
    NUMERICAL = "numerical"
    CATEGORICAL = "categorical"
    MIXED = "mixed"


class SelectionTechnique(str, Enum):
    """Feature selection techniques (14 advanced techniques)."""
    # Numerical → Numerical
    LASSO = "lasso"
    RFE = "rfe"
    DECISION_TREES_NUMERIC = "decision_trees_numeric"
    # Numerical → Categorical
    DECISION_TREES_CLASSIFIER = "decision_trees_classifier"
    RANDOM_FOREST_CLASSIFIER = "random_forest_classifier"
    XGBOOST_CLASSIFIER = "xgboost_classifier"
    MUTUAL_INFORMATION_CLASSIF = "mutual_info_classif"
    # Categorical → Numerical
    CATBOOST = "catboost"
    TARGET_ENCODING_PEARSON = "target_encoding_pearson"
    DECISION_TREES_REGRESSOR = "decision_trees_regressor"
    # Categorical → Categorical
    DECISION_TREES_CLASSIFIER_CAT = "decision_trees_classifier_cat"
    RELIEFF = "relieff"
    MUTUAL_INFORMATION_CLASSIF_CAT = "mutual_info_classif_cat"
    RANDOM_FOREST_CLASSIFIER_CAT = "random_forest_classifier_cat"


class ColumnInfo(BaseModel):
    """Information about a column in the dataset."""
    name: str
    dtype: str
    variable_type: VariableType
    null_count: int
    null_percentage: float
    unique_values: int

    class Config:
        json_schema_extra = {
            "example": {
                "name": "age",
                "dtype": "int64",
                "variable_type": "numerical",
                "null_count": 0,
                "null_percentage": 0.0,
                "unique_values": 85
            }
        }


class DatasetPreview(BaseModel):
    """Preview of uploaded dataset."""
    dataset_id: str
    filename: str
    shape: tuple = Field(..., description="(rows, columns)")
    columns: List[ColumnInfo]
    memory_usage_mb: float
    uploaded_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "dataset_id": "ds_12345",
                "filename": "mining_data.csv",
                "shape": [1000, 15],
                "memory_usage_mb": 2.5
            }
        }


class CorrelationMatrix(BaseModel):
    """Correlation analysis results."""
    method: str = Field(..., description="pearson, spearman, etc")
    correlations: Dict[str, Dict[str, float]]
    strong_correlations: List[tuple] = Field(..., description="Pairs with |corr| > 0.7")


class DatasetStatistics(BaseModel):
    """Statistical summary of dataset."""
    dataset_id: str
    total_rows: int
    total_columns: int
    numerical_columns: List[str]
    categorical_columns: List[str]
    missing_values: Dict[str, int]
    column_stats: Dict[str, Any]


class TechniqueRecommendation(BaseModel):
    """Recommended techniques based on data."""
    input_type: VariableType
    output_type: VariableType
    recommended_techniques: List[Dict[str, str]] = Field(
        ..., description="[{name, description, complexity}]"
    )
    rationale: str


class AnalysisRequest(BaseModel):
    """Request to perform feature selection analysis."""
    dataset_id: str
    technique: SelectionTechnique
    target_variable: str
    n_features_to_select: int = Field(default=10, ge=1, le=100)
    test_size: float = Field(default=0.2, ge=0.1, le=0.5)
    random_state: int = Field(default=42)
    parameters: Optional[Dict[str, Any]] = Field(default=None)

    class Config:
        json_schema_extra = {
            "example": {
                "dataset_id": "ds_12345",
                "technique": "random_forest",
                "target_variable": "price",
                "n_features_to_select": 10,
                "test_size": 0.2
            }
        }


class FeatureImportance(BaseModel):
    """Individual feature importance score."""
    feature_name: str
    importance_score: float
    rank: int


class AnalysisResult(BaseModel):
    """Results from feature selection analysis."""
    job_id: str
    dataset_id: str
    technique_used: SelectionTechnique
    target_variable: str
    selected_features: List[str]
    feature_importances: List[FeatureImportance]
    model_accuracy: float
    model_precision: float
    model_recall: float
    model_f1: float
    execution_time_seconds: float
    created_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_abc123",
                "selected_features": ["age", "income", "credit_score"],
                "feature_importances": [
                    {"feature_name": "credit_score", "importance_score": 0.45, "rank": 1},
                    {"feature_name": "income", "importance_score": 0.35, "rank": 2}
                ],
                "model_accuracy": 0.92
            }
        }


class VisualizationRequest(BaseModel):
    """Request for visualization of results."""
    job_id: str
    visualization_type: str = Field(
        ...,
        description="feature_importance, confusion_matrix, roc_curve, correlation_heatmap"
    )
    format: str = Field(default="png", description="png, svg, json")


class VisualizationResponse(BaseModel):
    """Visualization file response."""
    job_id: str
    visualization_type: str
    file_url: str
    file_size_kb: float
    created_at: datetime


class ExportRequest(BaseModel):
    """Request to export dataset with selected features."""
    job_id: str
    include_features: List[str]
    include_target: bool = True
    format: str = Field(default="csv", description="csv, parquet, json")


class ExportResponse(BaseModel):
    """Export response with download link."""
    file_name: str
    file_size_mb: float
    download_url: str
    expires_in_hours: int = 24
    created_at: datetime


class JobStatus(BaseModel):
    """Status of a background job."""
    job_id: str
    status: str = Field(..., description="pending, processing, completed, failed")
    progress_percentage: int
    message: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class UploadResponse(BaseModel):
    """Response after CSV upload."""
    dataset_id: str
    filename: str
    status: str = "success"
    message: str
    shape: tuple
    estimated_processing_time_seconds: int


class DatasetListItem(BaseModel):
    """A single dataset in the list."""
    dataset_id: str
    filename: str
    original_filename: str
    shape: List[int] = Field(..., description="[rows, columns]")
    total_rows: int
    total_columns: int
    uploaded_at: datetime
    memory_usage_mb: float
    status: str = "ready"


class DatasetListResponse(BaseModel):
    """List of all uploaded datasets with pagination info."""
    datasets: List[DatasetListItem]
    count: int = Field(..., description="Total number of datasets in database")
    limit: int = Field(default=10, description="Items per page")
    offset: int = Field(default=0, description="Starting position")


class AnalysisJobListItem(BaseModel):
    """A single job in the analysis history."""
    job_id: str
    dataset_id: str
    filename: str
    technique: str
    target_variable: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    execution_time_seconds: Optional[float] = None
    selected_features: Optional[List[str]] = None
    error_message: Optional[str] = None


class AnalysisJobListResponse(BaseModel):
    """List of all analysis jobs with pagination info."""
    jobs: List[AnalysisJobListItem]
    count: int = Field(..., description="Total number of jobs in database")
    limit: int = Field(default=50, description="Items per page")
    offset: int = Field(default=0, description="Starting position")
