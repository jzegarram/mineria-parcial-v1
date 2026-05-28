"""Individual endpoints for each of the 14 feature selection techniques."""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
import pandas as pd
from io import StringIO
import json
import logging
import time

from app.feature_selection.utils import prepare_data
from app.feature_selection.techniques_implementation import execute_technique_with_raw_scores
from app.feature_selection.validator import infer_input_type, infer_target_type, validate_technique_compatibility, get_technique_metadata
from app.feature_selection.normalized_response import (
    NormalizedFeatureSelectionResponse, FeatureRank, ExecutionMetadata,
    InputType, TargetType, TaskType, SelectionType, ScoreType
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/techniques", tags=["individual-techniques"])


# ════════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTION - Build normalized response directly
# ════════════════════════════════════════════════════════════════════════════════

def build_normalized_response(
    technique: str,
    selected_features,
    feature_names,
    target_col: str,
    feature_scores: dict,
    raw_scores: dict,
    input_type: InputType,
    target_type: TargetType,
    task_type: str,
    execution_time_ms: float,
    technique_meta: dict
) -> dict:
    """Build normalized response directly without using broken adapters."""

    # Get metadata
    selection_type = SelectionType(technique_meta.get('selection_type', 'embedded'))
    score_type = ScoreType(technique_meta.get('score_type', 'importance'))
    task_type_enum = TaskType.REGRESSION if task_type == 'regression' else TaskType.CLASSIFICATION

    # Create ranking
    sorted_features = sorted(feature_names, key=lambda f: abs(raw_scores.get(f, 0)), reverse=True)

    ranking = []
    for rank, feature in enumerate(sorted_features, 1):
        # Normalize scores to [0, 1]
        all_scores = list(raw_scores.values())
        min_score = min(all_scores) if all_scores else 0
        max_score = max(all_scores) if all_scores else 1
        score_range = max_score - min_score if max_score != min_score else 1

        raw = raw_scores.get(feature, 0)
        normalized = (abs(raw) - min_score) / score_range if score_range > 0 else 0.5

        ranking.append({
            'rank': rank,
            'feature': feature,
            'raw_score': float(raw),
            'normalized_score': float(max(0, min(1, normalized))),  # Clamp to [0, 1]
            'selected': feature in selected_features
        })

    return {
        "method": technique,
        "input_type": input_type.value,
        "target_type": target_type.value,
        "task_type": task_type_enum.value,
        "selection_type": selection_type.value,
        "score_type": score_type.value,
        "ranking": ranking,
        "selected_features": selected_features,
        "reduced_dataset_columns": selected_features + [target_col],
        "metadata": {
            "execution_time_ms": execution_time_ms,
            "warnings": []
        }
    }


async def analyze_with_technique(
    file: UploadFile,
    target_column: str,
    technique: str,
    k: int,
    task_type: str
):
    """Helper to execute analysis with a specific technique."""
    start_time = time.time()

    try:
        if not target_column:
            raise ValueError("target_column is required")

        contents = await file.read()
        df = pd.read_csv(StringIO(contents.decode()))

        if target_column not in df.columns:
            raise ValueError(f"Column '{target_column}' not found in CSV")

        # Prepare data
        X, y, feature_names, categorical_mask = prepare_data(df, target_column)

        # Infer and validate
        input_type = infer_input_type(X, categorical_mask=categorical_mask)
        target_type = infer_target_type(df[target_column])  # Use original before encoding

        is_valid, error_msg = validate_technique_compatibility(technique, input_type, target_type)
        if not is_valid:
            raise ValueError(f"Invalid technique: {error_msg}")

        # Execute technique
        selected_features, feature_scores, raw_scores = execute_technique_with_raw_scores(
            technique, X, y, feature_names, k
        )

        # Get metadata
        technique_meta = get_technique_metadata(technique)

        # Build response
        execution_time_ms = (time.time() - start_time) * 1000

        normalized_data = build_normalized_response(
            technique=technique,
            selected_features=selected_features,
            feature_names=feature_names,
            target_col=target_column,
            feature_scores=feature_scores,
            raw_scores=raw_scores,
            input_type=input_type,
            target_type=target_type,
            task_type=task_type,
            execution_time_ms=execution_time_ms,
            technique_meta=technique_meta
        )

        return {
            "status": "success",
            "data": normalized_data,
            "execution_details": {
                "technique": technique,
                "k": k,
                "task_type": task_type,
                "num_features": len(feature_names),
                "num_selected": len(selected_features),
            }
        }
    except Exception as e:
        logger.error(f"Error in {technique}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ════════════════════════════════════════════════════════════════════════════════
# 1️⃣ LASSO
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/lasso")
async def analyze_lasso(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """LASSO: L1 regularized regression for numeric features → numeric target."""
    return await analyze_with_technique(file, target_column, "lasso", k, "regression")


# ════════════════════════════════════════════════════════════════════════════════
# 2️⃣ RFE
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/rfe")
async def analyze_rfe(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
    task_type: str = Form("regression"),
):
    """RFE: Recursive Feature Elimination for numeric features."""
    return await analyze_with_technique(file, target_column, "rfe", k, task_type)


# ════════════════════════════════════════════════════════════════════════════════
# 3️⃣ DECISION TREES NUMERIC
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/decision-trees-numeric")
async def analyze_decision_trees_numeric(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Decision Trees for numeric features → numeric target (regression)."""
    return await analyze_with_technique(file, target_column, "decision_trees_numeric", k, "regression")


# ════════════════════════════════════════════════════════════════════════════════
# 4️⃣ DECISION TREES CLASSIFIER
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/decision-trees-classifier")
async def analyze_decision_trees_classifier(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Decision Trees for numeric features → categorical target (classification)."""
    return await analyze_with_technique(file, target_column, "decision_trees_classifier", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 5️⃣ RANDOM FOREST CLASSIFIER
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/random-forest-classifier")
async def analyze_random_forest_classifier(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Random Forest for numeric/mixed features → categorical target."""
    return await analyze_with_technique(file, target_column, "random_forest_classifier", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 6️⃣ XGBOOST CLASSIFIER
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/xgboost-classifier")
async def analyze_xgboost_classifier(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """XGBoost for numeric features → categorical target."""
    return await analyze_with_technique(file, target_column, "xgboost_classifier", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 7️⃣ MUTUAL INFORMATION CLASSIFIER
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/mutual-information-classifier")
async def analyze_mutual_info_classifier(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Mutual Information for numeric/mixed features → categorical target."""
    return await analyze_with_technique(file, target_column, "mutual_info_classif", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 8️⃣ MUTUAL INFORMATION CLASSIFIER (CATEGORICAL)
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/mutual-information-classifier-cat")
async def analyze_mutual_info_classifier_cat(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Mutual Information for categorical features → categorical target."""
    return await analyze_with_technique(file, target_column, "mutual_info_classif_cat", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 9️⃣ CATBOOST CLASSIFIER
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/catboost-classifier")
async def analyze_catboost_classifier(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """CatBoost for categorical features → categorical target (requires catboost library)."""
    return await analyze_with_technique(file, target_column, "catboost", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 🔟 TARGET ENCODING + PEARSON
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/target-encoding-pearson")
async def analyze_target_encoding_pearson(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Target Encoding + Pearson for categorical features → numeric target."""
    return await analyze_with_technique(file, target_column, "target_encoding_pearson", k, "regression")


# ════════════════════════════════════════════════════════════════════════════════
# 1️⃣1️⃣ DECISION TREES REGRESSOR (CATEGORICAL)
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/decision-trees-regressor-cat")
async def analyze_decision_trees_regressor_cat(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Decision Trees for categorical features → numeric target (regression)."""
    return await analyze_with_technique(file, target_column, "decision_trees_regressor", k, "regression")


# ════════════════════════════════════════════════════════════════════════════════
# 1️⃣2️⃣ RELIEFF
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/relieff")
async def analyze_relieff(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """ReliefF for categorical features → categorical target (requires scikit-rebate)."""
    return await analyze_with_technique(file, target_column, "relieff", k, "classification")


# ════════════════════════════════════════════════════════════════════════════════
# 1️⃣3️⃣ RANDOM FOREST CLASSIFIER (CATEGORICAL)
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/random-forest-classifier-cat")
async def analyze_random_forest_classifier_cat(
    file: UploadFile = File(...),
    target_column: str = Form(...),
    k: int = Form(10),
):
    """Random Forest for categorical features → categorical target."""
    return await analyze_with_technique(file, target_column, "random_forest_classifier_cat", k, "classification")
