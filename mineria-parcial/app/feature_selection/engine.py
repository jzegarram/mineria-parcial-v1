"""Feature Selection Engine - Main orchestrator."""

import pandas as pd
import time
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from typing import Dict, Any, List, Tuple

from .techniques_implementation import execute_technique_with_raw_scores
from .utils import prepare_data, calculate_regression_metrics, calculate_classification_metrics
from .validator import (
    validate_technique_compatibility,
    infer_input_type,
    infer_target_type,
    get_technique_metadata,
)
from .normalized_response import (
    NormalizedFeatureSelectionResponse,
    InputType,
    TargetType,
    TaskType,
    SelectionType,
    ScoreType,
)
from app.constants import RANDOM_STATE, TEST_SIZE_DEFAULT, N_ESTIMATORS_EVAL


class FeatureSelectionEngine:
    """
    Orchestrates feature selection analysis using any of the 14 advanced techniques.

    Single Responsibility: Only handles workflow orchestration, delegates to specialized classes.
    """

    def __init__(self, df: pd.DataFrame, target_col: str, task_type: str = 'classification'):
        self.df = df.copy()
        self.target_col = target_col
        self.task_type = task_type

        # Detect target type BEFORE encoding (important!)
        self._target_type_original = infer_target_type(df[target_col])

        self.X, self.y, self.feature_names, self.categorical_mask = prepare_data(df, target_col)

    def execute_analysis(
        self,
        technique: str,
        k: int = 10,
        test_size: float = TEST_SIZE_DEFAULT,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute feature selection with validation and normalized response.

        Args:
            technique: Technique ID (e.g., 'lasso', 'random_forest_classifier')
            k: Number of features to select
            test_size: Train/test split ratio
            **kwargs: Additional technique-specific parameters

        Returns:
            Dict with legacy structure (for backward compatibility)
        """
        start_time = time.time()

        # 1. Infer and validate
        input_type = infer_input_type(self.X, categorical_mask=self.categorical_mask)
        target_type = self._target_type_original  # Use original type before encoding

        is_valid, error_msg = validate_technique_compatibility(
            technique, input_type, target_type
        )
        if not is_valid:
            raise ValueError(f"Invalid technique configuration: {error_msg}")

        # 2. Execute feature selection (returns raw_scores)
        selected_features, feature_scores, raw_scores = execute_technique_with_raw_scores(
            technique, self.X, self.y, self.feature_names, k
        )

        # 3. Prepare data with selected features
        X_selected = self.X[selected_features]
        X_train, X_test, y_train, y_test = train_test_split(
            X_selected, self.y, test_size=test_size, random_state=RANDOM_STATE
        )

        # 4. Train evaluation model
        if self.task_type == 'regression':
            model = RandomForestRegressor(
                n_estimators=N_ESTIMATORS_EVAL,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            metrics = calculate_regression_metrics(y_test, y_pred)
        else:
            model = RandomForestClassifier(
                n_estimators=N_ESTIMATORS_EVAL,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            metrics = calculate_classification_metrics(y_test, y_pred)

        execution_time_ms = (time.time() - start_time) * 1000

        # 5. Return legacy format (for backward compatibility with API)
        return {
            'selected_features': selected_features,
            'feature_importances': feature_scores,
            'metrics': metrics,
            'selected_features_count': len(selected_features),
            'technique': technique,
            'raw_scores': raw_scores,
            'execution_time_ms': execution_time_ms,
        }

    def execute_analysis_normalized(
        self,
        technique: str,
        k: int = 10,
        test_size: float = TEST_SIZE_DEFAULT,
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """
        Execute feature selection and return normalized response (NEW).

        Returns:
            NormalizedFeatureSelectionResponse with all metadata
        """
        start_time = time.time()

        # 1. Infer and validate
        input_type = infer_input_type(self.X, categorical_mask=self.categorical_mask)
        target_type = self._target_type_original  # Use original type before encoding

        is_valid, error_msg = validate_technique_compatibility(
            technique, input_type, target_type
        )
        if not is_valid:
            raise ValueError(f"Invalid technique configuration: {error_msg}")

        # 2. Execute feature selection (returns raw_scores)
        selected_features, feature_scores, raw_scores = execute_technique_with_raw_scores(
            technique, self.X, self.y, self.feature_names, k
        )

        # 3. Get technique metadata
        technique_meta = get_technique_metadata(technique)

        # 4. Import and use appropriate adapter
        from . import adapters
        adapter_name = self._get_adapter_name(technique)
        adapter_class = getattr(adapters, adapter_name)

        execution_time_ms = (time.time() - start_time) * 1000

        # 5. Adapt to normalized format
        # Prepare common arguments
        adapt_kwargs = {
            'selected_features': selected_features,
            'feature_names': self.feature_names,
            'target_col': self.target_col,
            'execution_time_ms': execution_time_ms,
            'raw_scores': raw_scores,
            'scores': feature_scores,
        }

        # Add metadata if using ImportanceAdapter
        if adapter_name == "ImportanceAdapter":
            adapt_kwargs.update({
                'method': technique,
                'input_type': input_type,
                'target_type': target_type,
                'task_type': TaskType.REGRESSION if self.task_type == 'regression' else TaskType.CLASSIFICATION,
                'selection_type': technique_meta.get('selection_type', SelectionType.EMBEDDED),
                'score_type': technique_meta.get('score_type', ScoreType.IMPORTANCE),
                'importance_dict': feature_scores,
            })
            # Remove duplicate raw_scores/scores for ImportanceAdapter
            adapt_kwargs.pop('scores', None)

        # Merge with kwargs (but don't override existing keys)
        extra_kwargs = {k.replace('_dict', ''): v for k, v in kwargs.items()}
        for k, v in extra_kwargs.items():
            if k not in adapt_kwargs:
                adapt_kwargs[k] = v

        normalized_response = adapter_class.adapt(**adapt_kwargs)

        return normalized_response

    def _get_adapter_name(self, technique: str) -> str:
        """Map technique ID to adapter class name."""
        adapter_map = {
            "lasso": "LassoAdapter",
            "rfe": "RFEAdapter",
            "target_encoding_pearson": "PearsonAdapter",
            "xgboost_classifier": "XGBoostAdapter",
            "relieff": "ReliefFAdapter",
        }
        return adapter_map.get(technique, "ImportanceAdapter")
