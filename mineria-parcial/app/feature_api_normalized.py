"""API endpoints for normalized feature selection responses."""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import tempfile
import os
from io import StringIO
from app.feature_selection.engine import FeatureSelectionEngine
from app.feature_selection.normalized_response import NormalizedFeatureSelectionResponse

router = APIRouter(prefix="/api/features", tags=["feature-selection-normalized"])


class AnalysisRequest(BaseModel):
    """Request for feature selection analysis."""
    technique: str
    k: int = 10
    task_type: str = 'classification'  # 'regression' or 'classification'


class AnalysisResponse(BaseModel):
    """Response containing normalized feature selection results."""
    status: str = 'success'
    data: NormalizedFeatureSelectionResponse
    execution_details: dict = {}


@router.post("/analyze-normalized")
async def analyze_normalized(
    file: UploadFile = File(...),
    target_column: str = Form(None),
    technique: str = Form("random_forest_classifier"),
    k: int = Form(10),
    task_type: str = Form('classification')
) -> AnalysisResponse:
    """
    Execute feature selection and return normalized response.

    Args:
        file: CSV file with features and target
        target_column: Name of target column
        technique: Technique ID (e.g., 'lasso', 'random_forest_classifier')
        k: Number of features to select
        task_type: 'regression' or 'classification'

    Returns:
        AnalysisResponse with NormalizedFeatureSelectionResponse
    """
    try:
        # Read file
        contents = await file.read()
        df = pd.read_csv(__import__('io').StringIO(contents.decode()))

        if target_column is None:
            raise HTTPException(status_code=400, detail="target_column is required")

        if target_column not in df.columns:
            raise HTTPException(
                status_code=400,
                detail=f"target_column '{target_column}' not found in CSV"
            )

        # Validate technique
        valid_techniques = [
            'lasso', 'rfe', 'decision_trees_numeric',
            'decision_trees_classifier', 'random_forest_classifier',
            'xgboost_classifier', 'mutual_info_classif',
            'catboost', 'target_encoding_pearson', 'decision_trees_regressor',
            'decision_trees_classifier_cat', 'relieff',
            'mutual_info_classif_cat', 'random_forest_classifier_cat'
        ]
        if technique not in valid_techniques:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown technique: {technique}. Valid: {valid_techniques}"
            )

        # Create engine and execute
        engine = FeatureSelectionEngine(df, target_column, task_type=task_type)
        normalized_response = engine.execute_analysis_normalized(
            technique=technique,
            k=k
        )

        return AnalysisResponse(
            status='success',
            data=normalized_response,
            execution_details={
                'technique': technique,
                'k': k,
                'task_type': task_type,
                'num_features': len(normalized_response.ranking),
                'num_selected': len(normalized_response.selected_features),
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/techniques")
async def list_techniques():
    """List all available techniques with metadata."""
    from app.feature_selection.techniques_implementation import TECHNIQUE_CLASSES

    # Technique metadata
    TECHNIQUE_METADATA = {
        'lasso': {'name': 'LASSO', 'description': 'L1 regularized regression'},
        'rfe': {'name': 'RFE', 'description': 'Recursive Feature Elimination'},
        'decision_trees_numeric': {'name': 'Decision Trees (Regression)', 'description': 'Decision Tree for numeric targets'},
        'decision_trees_classifier': {'name': 'Decision Trees (Classification)', 'description': 'Decision Tree for categorical targets'},
        'random_forest_classifier': {'name': 'Random Forest Classifier', 'description': 'Random Forest with numeric features'},
        'xgboost_classifier': {'name': 'XGBoost Classifier', 'description': 'Extreme Gradient Boosting'},
        'mutual_info_classif': {'name': 'Mutual Information (Classification)', 'description': 'Information theory based'},
        'catboost': {'name': 'CatBoost', 'description': 'Categorical Boosting'},
        'target_encoding_pearson': {'name': 'Target Encoding + Pearson', 'description': 'For categorical features'},
        'decision_trees_regressor': {'name': 'Decision Trees (Regression Cat)', 'description': 'DT for categorical features'},
        'decision_trees_classifier_cat': {'name': 'Decision Trees (Classification Cat)', 'description': 'DT for categorical data'},
        'relieff': {'name': 'ReliefF', 'description': 'Relief algorithm for feature selection'},
        'mutual_info_classif_cat': {'name': 'Mutual Information (Cat)', 'description': 'MI for categorical data'},
        'random_forest_classifier_cat': {'name': 'Random Forest Classifier (Cat)', 'description': 'RF for categorical data'},
    }

    techniques = []
    for technique_id in TECHNIQUE_CLASSES.keys():
        meta = TECHNIQUE_METADATA.get(technique_id, {})
        techniques.append({
            'id': technique_id,
            'name': meta.get('name', technique_id.replace('_', ' ').title()),
            'description': meta.get('description', ''),
        })

    return {
        'status': 'success',
        'count': len(techniques),
        'techniques': techniques
    }


@router.post("/compare")
async def compare_techniques(
    file: UploadFile = File(...),
    target_column: str = Form(None),
    technique_1: str = Form(None),
    technique_2: str = Form(None),
    technique_3: str = Form(None),
    k: int = Form(5),
    task_type: str = Form('classification')
):
    """
    Compare multiple techniques on same dataset.

    Args:
        file: CSV file
        target_column: Target column name
        technique_1, technique_2, technique_3: Technique IDs to compare
        k: Number of features to select per technique
        task_type: 'regression' or 'classification'

    Returns:
        Comparison of results from all techniques
    """
    try:
        if target_column is None:
            raise HTTPException(status_code=400, detail="target_column is required")

        # Collect techniques (at least one required)
        techniques = [t for t in [technique_1, technique_2, technique_3] if t is not None]
        if len(techniques) == 0:
            raise HTTPException(status_code=400, detail="At least one technique required")

        # Read file
        contents = await file.read()
        df = pd.read_csv(StringIO(contents.decode()))

        if target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Column '{target_column}' not found")

        # Run all techniques
        results = []
        engine = FeatureSelectionEngine(df, target_column, task_type=task_type)

        for technique in techniques:
            try:
                response = engine.execute_analysis_normalized(
                    technique=technique,
                    k=k
                )
                results.append({
                    'technique': technique,
                    'status': 'success',
                    'selected_features': response.selected_features,
                    'execution_time_ms': response.metadata.execution_time_ms,
                    'score_type': response.score_type.value,
                    'top_3_features': [r.feature for r in response.ranking[:3]]
                })
            except Exception as e:
                results.append({
                    'technique': technique,
                    'status': 'error',
                    'error': str(e)
                })

        return {
            'status': 'success',
            'dataset_shape': list(df.shape),
            'target_column': target_column,
            'task_type': task_type,
            'k': k,
            'num_techniques': len(techniques),
            'results': results
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
