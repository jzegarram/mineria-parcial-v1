"""Validator for technique compatibility with input/output types."""

from typing import Tuple, List
from .normalized_response import InputType, TargetType, SelectionType, TaskType, ScoreType


# Configuration compatibility matrix
TECHNIQUE_COMPATIBILITY = {
    # Numérica → Numérica
    "lasso": {
        "input_type": InputType.NUMERICAL,
        "target_type": TargetType.NUMERICAL,
        "task_type": TaskType.REGRESSION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.COEFFICIENT,
    },
    "rfe": {
        "input_type": InputType.NUMERICAL,
        "target_type": TargetType.NUMERICAL,
        "task_type": TaskType.REGRESSION,
        "selection_type": SelectionType.WRAPPER,
        "score_type": ScoreType.RANKING,
    },
    "decision_trees_numeric": {
        "input_type": InputType.NUMERICAL,
        "target_type": TargetType.NUMERICAL,
        "task_type": TaskType.REGRESSION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },

    # Numérica o MIXED → Categórica
    "decision_trees_classifier": {
        "input_type": InputType.MIXED,  # Allow both NUMERICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },
    "random_forest_classifier": {
        "input_type": InputType.MIXED,  # Allow both NUMERICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },
    "xgboost_classifier": {
        "input_type": InputType.MIXED,  # Allow both NUMERICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.GAIN,  # Explicitly using GAIN
    },
    "mutual_info_classif": {
        "input_type": InputType.MIXED,  # Allow both NUMERICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.FILTER,
        "score_type": ScoreType.MUTUAL_INFORMATION,
    },

    # Categórica o MIXED → Numérica
    "catboost": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.CATEGORICAL,  # CatBoost is for classification
        "task_type": TaskType.CLASSIFICATION,  # Classification task
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },
    "target_encoding_pearson": {
        "input_type": InputType.CATEGORICAL,
        "target_type": TargetType.NUMERICAL,
        "task_type": TaskType.REGRESSION,
        "selection_type": SelectionType.FILTER,
        "score_type": ScoreType.CORRELATION,
    },
    "decision_trees_regressor": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.NUMERICAL,
        "task_type": TaskType.REGRESSION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },

    # Categórica o MIXED → Categórica
    "decision_trees_classifier_cat": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },
    "relieff": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.FILTER,
        "score_type": ScoreType.RELIEFF_SCORE,
    },
    "mutual_info_classif_cat": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.FILTER,
        "score_type": ScoreType.MUTUAL_INFORMATION,
    },
    "random_forest_classifier_cat": {
        "input_type": InputType.MIXED,  # Allow both CATEGORICAL and MIXED
        "target_type": TargetType.CATEGORICAL,
        "task_type": TaskType.CLASSIFICATION,
        "selection_type": SelectionType.EMBEDDED,
        "score_type": ScoreType.IMPORTANCE,
    },
}


def infer_input_type(X, categorical_mask=None) -> InputType:
    """
    Infer input type from DataFrame.

    Args:
        X: DataFrame (may be encoded or not)
        categorical_mask: List of originally categorical columns (preferred)
    """
    # If categorical_mask provided, use it (more accurate for encoded data)
    if categorical_mask is not None:
        num_categorical = len(categorical_mask)
        num_numerical = len(X.columns) - num_categorical

        if num_categorical == 0:
            return InputType.NUMERICAL
        elif num_numerical == 0:
            return InputType.CATEGORICAL
        else:
            return InputType.MIXED

    # Fallback: detect from dtype
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    numerical_cols = X.select_dtypes(include=['int64', 'float64']).columns.tolist()

    if len(categorical_cols) == 0:
        return InputType.NUMERICAL
    elif len(numerical_cols) == 0:
        return InputType.CATEGORICAL
    else:
        return InputType.MIXED


def infer_target_type(y) -> TargetType:
    """Infer target type from Series."""
    if y.dtype in ['int64', 'float64']:
        return TargetType.NUMERICAL
    else:
        return TargetType.CATEGORICAL


def validate_technique_compatibility(
    technique_id: str,
    input_type: InputType,
    target_type: TargetType
) -> Tuple[bool, str]:
    """
    Validate if technique is compatible with input/target types.
    MIXED types are automatically adapted to match technique requirements.

    Returns:
        (is_valid, error_message)
    """
    if technique_id not in TECHNIQUE_COMPATIBILITY:
        return False, f"Unknown technique: {technique_id}"

    expected = TECHNIQUE_COMPATIBILITY[technique_id]
    expected_input = expected["input_type"]
    expected_target = expected["target_type"]

    # MIXED input/target can be automatically adapted (encoded/decoded as needed)
    # Only fail if specific type doesn't match what's needed
    if input_type != InputType.MIXED:
        if expected_input != InputType.MIXED and input_type != expected_input:
            return False, (
                f"Technique '{technique_id}' expects {expected_input.value} input features, "
                f"but got {input_type.value}"
            )

    if target_type != expected_target:
        return False, (
            f"Technique '{technique_id}' expects {expected_target.value} target, "
            f"but got {target_type.value}"
        )

    return True, ""


def get_technique_metadata(technique_id: str):
    """Get expected metadata for a technique."""
    if technique_id not in TECHNIQUE_COMPATIBILITY:
        return None
    return TECHNIQUE_COMPATIBILITY[technique_id]
