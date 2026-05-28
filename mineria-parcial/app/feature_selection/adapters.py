"""Adapters to normalize technique outputs to common response format."""

import numpy as np
from typing import Dict, List, Tuple
from .normalized_response import (
    NormalizedFeatureSelectionResponse,
    FeatureRank,
    ExecutionMetadata,
    InputType,
    TargetType,
    TaskType,
    SelectionType,
    ScoreType,
)


class TechniqueAdapter:
    """Base adapter for techniques."""

    @staticmethod
    def create_response(
        method: str,
        input_type: InputType,
        target_type: TargetType,
        task_type: TaskType,
        selection_type: SelectionType,
        score_type: ScoreType,
        selected_features: List[str],
        scores: Dict[str, float],
        feature_names: List[str],
        target_col: str,
        raw_scores: Dict[str, float] = None,
        algorithm_params: Dict = None,
        execution_time_ms: float = 0.0,
        warnings: List[str] = None,
    ) -> NormalizedFeatureSelectionResponse:
        """
        Create normalized response.

        Args:
            raw_scores: Original scores (may differ from normalized)
            If None, uses scores as raw
        """
        if raw_scores is None:
            raw_scores = scores

        if algorithm_params is None:
            algorithm_params = {}

        if warnings is None:
            warnings = []

        # Normalize scores to [0, 1]
        min_score = min(scores.values()) if scores else 0
        max_score = max(scores.values()) if scores else 1
        range_score = max_score - min_score if max_score != min_score else 1

        normalized_scores = {}
        if range_score > 0:
            normalized_scores = {
                feat: (score - min_score) / range_score
                for feat, score in scores.items()
            }
        else:
            normalized_scores = {feat: 0.5 for feat in scores}

        # Sort by raw score (descending)
        sorted_features = sorted(
            feature_names,
            key=lambda f: abs(raw_scores.get(f, 0)),
            reverse=True
        )

        # Create ranking
        ranking = []
        for rank, feature in enumerate(sorted_features, 1):
            ranking.append(
                FeatureRank(
                    feature=feature,
                    raw_score=raw_scores.get(feature, 0),
                    normalized_score=normalized_scores.get(feature, 0),
                    rank=rank,
                    selected=feature in selected_features,
                )
            )

        reduced_cols = selected_features + [target_col]

        return NormalizedFeatureSelectionResponse(
            method=method,
            input_type=input_type,
            target_type=target_type,
            task_type=task_type,
            selection_type=selection_type,
            score_type=score_type,
            ranking=ranking,
            selected_features=selected_features,
            reduced_dataset_columns=reduced_cols,
            metadata=ExecutionMetadata(
                algorithm_params=algorithm_params,
                execution_time_ms=execution_time_ms,
                warnings=warnings,
            ),
        )


class LassoAdapter(TechniqueAdapter):
    """Adapter for LASSO - preserves sign of coefficients."""

    @staticmethod
    def adapt(
        selected_features: List[str],
        feature_names: List[str],
        target_col: str,
        scores: Dict[str, float] = None,
        raw_scores: Dict[str, float] = None,
        coef_dict: Dict[str, float] = None,  # Backward compatibility
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """
        LASSO: raw_score preserves sign, normalized uses absolute value.
        """
        # Support both old (coef_dict) and new (scores/raw_scores) calling styles
        if scores is None and coef_dict is not None:
            scores = {feat: abs(score) for feat, score in coef_dict.items()}
            raw_scores = coef_dict.copy()
        elif raw_scores is None:
            raw_scores = scores.copy() if scores else {}

        # Ensure scores (normalized) uses absolute values
        if scores is None:
            scores = {}
        normalized_scores = {feat: abs(score) for feat, score in raw_scores.items()}

        return TechniqueAdapter.create_response(
            method="lasso",
            input_type=InputType.NUMERICAL,
            target_type=TargetType.NUMERICAL,
            task_type=TaskType.REGRESSION,
            selection_type=SelectionType.EMBEDDED,
            score_type=ScoreType.COEFFICIENT,
            selected_features=selected_features,
            scores=normalized_scores,
            raw_scores=raw_scores,
            feature_names=feature_names,
            target_col=target_col,
            warnings=["LASSO coefficient sign indicates direction (positive/negative relationship)"],
            **kwargs
        )


class RFEAdapter(TechniqueAdapter):
    """Adapter for RFE - handles ranking inversion."""

    @staticmethod
    def adapt(
        selected_features: List[str],
        feature_names: List[str],
        target_col: str,
        scores: Dict[str, float] = None,
        raw_scores: Dict[str, float] = None,
        ranking_dict: Dict[str, float] = None,  # Backward compatibility
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """
        RFE: ranking_ is 1=selected, 2=first to eliminate, etc. (lower is better).
        We invert: 1→n, n→1 to make it intuitive.
        """
        # Support both old (ranking_dict) and new (scores/raw_scores) calling styles
        if raw_scores is None and ranking_dict is not None:
            raw_scores = ranking_dict.copy()
        elif raw_scores is None:
            raw_scores = scores.copy() if scores else {}

        # RFE ranking is inverse: 1 is best, n is worst
        # Use raw_scores as the original ranking
        if scores is None:
            max_rank = max(raw_scores.values()) if raw_scores else 1
            scores = {
                feat: max_rank + 1 - rank
                for feat, rank in raw_scores.items()
            }

        return TechniqueAdapter.create_response(
            method="rfe",
            input_type=InputType.NUMERICAL,
            target_type=TargetType.NUMERICAL,
            task_type=TaskType.REGRESSION,
            selection_type=SelectionType.WRAPPER,
            score_type=ScoreType.RANKING,
            selected_features=selected_features,
            scores=scores,  # Inverted ranking
            raw_scores=raw_scores,  # Keep original
            feature_names=feature_names,
            target_col=target_col,
            warnings=["RFE ranking inverted for intuitive display (higher=better)"],
            **kwargs
        )


class PearsonAdapter(TechniqueAdapter):
    """Adapter for Pearson/Target Encoding - preserves correlation sign."""

    @staticmethod
    def adapt(
        selected_features: List[str],
        feature_names: List[str],
        target_col: str,
        scores: Dict[str, float] = None,
        raw_scores: Dict[str, float] = None,
        corr_dict: Dict[str, float] = None,  # Backward compatibility
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """
        Pearson: raw_score preserves sign (-1 to 1), normalized uses absolute value.
        """
        # Support both old (corr_dict) and new (scores/raw_scores) calling styles
        if raw_scores is None and corr_dict is not None:
            raw_scores = corr_dict.copy()
        elif raw_scores is None:
            raw_scores = scores.copy() if scores else {}

        # Ensure scores (normalized) uses absolute values
        if scores is None:
            scores = {feat: abs(score) for feat, score in raw_scores.items()}

        return TechniqueAdapter.create_response(
            method="target_encoding_pearson",
            input_type=InputType.CATEGORICAL,
            target_type=TargetType.NUMERICAL,
            task_type=TaskType.REGRESSION,
            selection_type=SelectionType.FILTER,
            score_type=ScoreType.CORRELATION,
            selected_features=selected_features,
            scores=scores,
            raw_scores=raw_scores,
            feature_names=feature_names,
            target_col=target_col,
            warnings=["Pearson correlation sign indicates direction (positive/negative)"],
            **kwargs
        )


class ImportanceAdapter(TechniqueAdapter):
    """Adapter for tree-based methods (feature importance)."""

    @staticmethod
    def adapt(
        method: str,
        selected_features: List[str],
        importance_dict: Dict[str, float],
        feature_names: List[str],
        target_col: str,
        input_type: InputType,
        target_type: TargetType,
        task_type: TaskType,
        selection_type: SelectionType,
        score_type: ScoreType = ScoreType.IMPORTANCE,
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """Generic adapter for feature importance (trees, forests, etc)."""

        return TechniqueAdapter.create_response(
            method=method,
            input_type=input_type,
            target_type=target_type,
            task_type=task_type,
            selection_type=selection_type,
            score_type=score_type,
            selected_features=selected_features,
            scores=importance_dict,
            raw_scores=importance_dict,
            feature_names=feature_names,
            target_col=target_col,
            **kwargs
        )


class XGBoostAdapter(TechniqueAdapter):
    """Adapter for XGBoost - explicit importance type."""

    @staticmethod
    def adapt(
        selected_features: List[str],
        importance_dict: Dict[str, float],
        feature_names: List[str],
        target_col: str,
        importance_type: str = "gain",
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """XGBoost with explicit importance_type (gain, weight, cover)."""

        score_type_map = {
            "gain": ScoreType.GAIN,
            "weight": ScoreType.WEIGHT,
            "cover": ScoreType.COVER,
        }
        score_type = score_type_map.get(importance_type, ScoreType.GAIN)

        return TechniqueAdapter.create_response(
            method="xgboost_classifier",
            input_type=InputType.NUMERICAL,
            target_type=TargetType.CATEGORICAL,
            task_type=TaskType.CLASSIFICATION,
            selection_type=SelectionType.EMBEDDED,
            score_type=score_type,
            selected_features=selected_features,
            scores=importance_dict,
            raw_scores=importance_dict,
            feature_names=feature_names,
            target_col=target_col,
            algorithm_params={"importance_type": importance_type},
            **kwargs
        )


class ReliefFAdapter(TechniqueAdapter):
    """Adapter for ReliefF."""

    @staticmethod
    def adapt(
        selected_features: List[str],
        scores_dict: Dict[str, float],
        feature_names: List[str],
        target_col: str,
        fallback_used: bool = False,
        fallback_method: str = None,
        **kwargs
    ) -> NormalizedFeatureSelectionResponse:
        """ReliefF with optional fallback notification."""

        warnings = []
        if fallback_used:
            warnings.append(
                f"ReliefF fallback applied: actual method used was {fallback_method}"
            )

        return TechniqueAdapter.create_response(
            method="relieff",
            input_type=InputType.CATEGORICAL,
            target_type=TargetType.CATEGORICAL,
            task_type=TaskType.CLASSIFICATION,
            selection_type=SelectionType.FILTER,
            score_type=ScoreType.RELIEFF_SCORE,
            selected_features=selected_features,
            scores=scores_dict,
            raw_scores=scores_dict,
            feature_names=feature_names,
            target_col=target_col,
            warnings=warnings,
            **kwargs
        )
