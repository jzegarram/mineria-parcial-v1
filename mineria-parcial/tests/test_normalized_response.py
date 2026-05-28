"""Tests for normalized response structure and validators."""

import pytest
import pandas as pd
import numpy as np
from app.feature_selection.normalized_response import (
    InputType, TargetType, TaskType, SelectionType, ScoreType,
    NormalizedFeatureSelectionResponse, FeatureRank, ExecutionMetadata,
)
from app.feature_selection.validator import (
    validate_technique_compatibility,
    infer_input_type,
    infer_target_type,
    TECHNIQUE_COMPATIBILITY,
)
from app.feature_selection.adapters import (
    LassoAdapter, RFEAdapter, PearsonAdapter, XGBoostAdapter, ImportanceAdapter,
)


class TestValidator:
    """Test technique compatibility validator."""

    def test_infer_input_type_numerical(self):
        """Test inferring numerical input type."""
        X = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        assert infer_input_type(X) == InputType.NUMERICAL

    def test_infer_input_type_categorical(self):
        """Test inferring categorical input type."""
        X = pd.DataFrame({'a': ['x', 'y', 'z'], 'b': ['p', 'q', 'r']})
        assert infer_input_type(X) == InputType.CATEGORICAL

    def test_infer_input_type_mixed(self):
        """Test inferring mixed input type."""
        X = pd.DataFrame({'a': [1, 2, 3], 'b': ['x', 'y', 'z']})
        assert infer_input_type(X) == InputType.MIXED

    def test_infer_target_numerical(self):
        """Test inferring numerical target."""
        y = pd.Series([1.0, 2.0, 3.0])
        assert infer_target_type(y) == TargetType.NUMERICAL

    def test_infer_target_categorical(self):
        """Test inferring categorical target."""
        y = pd.Series(['a', 'b', 'c'])
        assert infer_target_type(y) == TargetType.CATEGORICAL

    def test_valid_lasso_configuration(self):
        """Test LASSO accepts numerical input and target."""
        is_valid, msg = validate_technique_compatibility(
            "lasso",
            InputType.NUMERICAL,
            TargetType.NUMERICAL
        )
        assert is_valid is True
        assert msg == ""

    def test_invalid_lasso_with_categorical_target(self):
        """Test LASSO rejects categorical target."""
        is_valid, msg = validate_technique_compatibility(
            "lasso",
            InputType.NUMERICAL,
            TargetType.CATEGORICAL
        )
        assert is_valid is False
        assert "categorical" in msg.lower()

    def test_valid_random_forest_classifier(self):
        """Test Random Forest Classifier configuration."""
        is_valid, msg = validate_technique_compatibility(
            "random_forest_classifier",
            InputType.NUMERICAL,
            TargetType.CATEGORICAL
        )
        assert is_valid is True

    def test_invalid_random_forest_with_numerical_target(self):
        """Test Random Forest Classifier rejects numerical target."""
        is_valid, msg = validate_technique_compatibility(
            "random_forest_classifier",
            InputType.NUMERICAL,
            TargetType.NUMERICAL
        )
        assert is_valid is False

    def test_valid_relieff(self):
        """Test ReliefF configuration."""
        is_valid, msg = validate_technique_compatibility(
            "relieff",
            InputType.CATEGORICAL,
            TargetType.CATEGORICAL
        )
        assert is_valid is True

    def test_unknown_technique(self):
        """Test unknown technique."""
        is_valid, msg = validate_technique_compatibility(
            "unknown_technique",
            InputType.NUMERICAL,
            TargetType.NUMERICAL
        )
        assert is_valid is False
        assert "unknown" in msg.lower()


class TestNormalizedResponse:
    """Test normalized response structure."""

    def test_feature_rank_creation(self):
        """Test FeatureRank object creation."""
        rank = FeatureRank(
            feature="income",
            raw_score=0.45,
            normalized_score=0.95,
            rank=1,
            selected=True,
        )
        assert rank.feature == "income"
        assert rank.rank == 1

    def test_normalized_response_creation(self):
        """Test NormalizedFeatureSelectionResponse creation."""
        response = NormalizedFeatureSelectionResponse(
            method="lasso",
            input_type=InputType.NUMERICAL,
            target_type=TargetType.NUMERICAL,
            task_type=TaskType.REGRESSION,
            selection_type=SelectionType.EMBEDDED,
            score_type=ScoreType.COEFFICIENT,
            ranking=[
                FeatureRank(
                    feature="income",
                    raw_score=0.45,
                    normalized_score=0.95,
                    rank=1,
                    selected=True,
                )
            ],
            selected_features=["income"],
            reduced_dataset_columns=["income", "target"],
        )
        assert response.method == "lasso"
        assert len(response.ranking) == 1
        assert response.ranking[0].selected is True


class TestAdapters:
    """Test technique adapters."""

    def test_lasso_adapter_preserves_sign(self):
        """Test LASSO adapter preserves coefficient sign."""
        response = LassoAdapter.adapt(
            selected_features=["income"],
            coef_dict={"income": -0.82, "age": 0.15},
            feature_names=["income", "age"],
            target_col="target",
            execution_time_ms=100,
        )

        # Find income in ranking
        income_rank = [r for r in response.ranking if r.feature == "income"][0]

        # Raw score should preserve sign
        assert income_rank.raw_score == -0.82
        # Normalized should be positive
        assert income_rank.normalized_score > 0

    def test_rfe_adapter_inverts_ranking(self):
        """Test RFE adapter inverts ranking correctly."""
        # RFE ranking: 1=best, 3=worst
        rfe_ranking = {"income": 1, "age": 2, "debt": 3}

        response = RFEAdapter.adapt(
            selected_features=["income"],
            ranking_dict=rfe_ranking,
            feature_names=["income", "age", "debt"],
            target_col="target",
            execution_time_ms=100,
        )

        # Get scores
        income_score = [r.normalized_score for r in response.ranking
                       if r.feature == "income"][0]
        debt_score = [r.normalized_score for r in response.ranking
                     if r.feature == "debt"][0]

        # Income should have higher normalized score (better ranking)
        assert income_score > debt_score

    def test_pearson_adapter_preserves_sign(self):
        """Test Pearson adapter preserves correlation sign."""
        response = PearsonAdapter.adapt(
            selected_features=["income"],
            corr_dict={"income": -0.73, "age": 0.42},
            feature_names=["income", "age"],
            target_col="target",
            execution_time_ms=100,
        )

        # Find income in ranking
        income_rank = [r for r in response.ranking if r.feature == "income"][0]

        # Raw score should preserve sign
        assert income_rank.raw_score == -0.73
        # Normalized should be positive
        assert income_rank.normalized_score > 0

    def test_xgboost_adapter_specifies_gain(self):
        """Test XGBoost adapter uses 'gain' by default."""
        response = XGBoostAdapter.adapt(
            selected_features=["income"],
            importance_dict={"income": 0.45, "age": 0.32},
            feature_names=["income", "age"],
            target_col="target",
            importance_type="gain",
            execution_time_ms=100,
        )

        assert response.score_type == ScoreType.GAIN
        assert response.metadata.algorithm_params["importance_type"] == "gain"

    def test_adapter_warnings_included(self):
        """Test adapter includes warnings in metadata."""
        response = LassoAdapter.adapt(
            selected_features=["income"],
            coef_dict={"income": 0.45},
            feature_names=["income"],
            target_col="target",
            execution_time_ms=100,
        )

        assert len(response.metadata.warnings) > 0
        assert "sign" in response.metadata.warnings[0].lower()


class TestScorePreservation:
    """Test that raw scores are preserved correctly."""

    def test_lasso_raw_score_has_sign(self):
        """Test LASSO raw_score preserves sign."""
        coef_dict = {"feat1": -0.5, "feat2": 0.3}
        response = LassoAdapter.adapt(
            selected_features=["feat1"],
            coef_dict=coef_dict,
            feature_names=["feat1", "feat2"],
            target_col="target",
        )

        # Check raw_scores
        for rank in response.ranking:
            if rank.feature == "feat1":
                assert rank.raw_score == -0.5
            elif rank.feature == "feat2":
                assert rank.raw_score == 0.3

    def test_normalized_scores_always_positive(self):
        """Test normalized scores are in [0, 1] range."""
        response = LassoAdapter.adapt(
            selected_features=["feat1"],
            coef_dict={"feat1": -0.5, "feat2": 0.3},
            feature_names=["feat1", "feat2"],
            target_col="target",
        )

        for rank in response.ranking:
            assert 0 <= rank.normalized_score <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
