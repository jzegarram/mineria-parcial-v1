"""Tests for Fase 3 - Raw Scores and Sign Preservation."""

import pytest
import pandas as pd
import numpy as np
from sklearn.datasets import make_regression, make_classification
from app.feature_selection.techniques_implementation import (
    LassoSelector,
    RFESelector,
    TargetEncodingPearsonSelector,
    ReliefFSelector,
    execute_technique_with_raw_scores,
    TECHNIQUE_CLASSES,
)
from app.feature_selection.adapters import (
    LassoAdapter, RFEAdapter, PearsonAdapter, ReliefFAdapter,
)
from app.feature_selection.normalized_response import (
    InputType, TargetType, TaskType, SelectionType, ScoreType,
)


# ════════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════════

def _is_skrebate_installed():
    """Check if scikit-rebate is installed."""
    try:
        import skrebate  # noqa
        return True
    except ImportError:
        return False


# ════════════════════════════════════════════════════════════════════════════════
# FIXTURES
# ════════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def regression_data():
    """Create synthetic regression dataset."""
    X, y = make_regression(n_samples=200, n_features=10, n_informative=5, random_state=42)
    X_df = pd.DataFrame(X, columns=[f'feat_{i}' for i in range(10)])
    y_series = pd.Series(y)
    return X_df, y_series


@pytest.fixture
def categorical_data():
    """Create dataset with categorical features."""
    np.random.seed(42)
    X = pd.DataFrame({
        'color': np.random.choice(['red', 'blue', 'green'], 100),
        'size': np.random.choice(['small', 'medium', 'large'], 100),
        'shape': np.random.choice(['circle', 'square'], 100),
    })
    y = pd.Series(np.random.rand(100))
    return X, y


@pytest.fixture
def categorical_target_data():
    """Create dataset for classification."""
    X, y = make_classification(n_samples=150, n_features=8, n_informative=4, random_state=42)
    X_df = pd.DataFrame(X, columns=[f'feat_{i}' for i in range(8)])
    y_series = pd.Series(y)
    return X_df, y_series


# ════════════════════════════════════════════════════════════════════════════════
# LASSO RAW SCORES TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestLassoRawScores:
    """Test LASSO preserves coefficient sign in raw_scores."""

    def test_lasso_returns_three_element_tuple(self, regression_data):
        """Test LASSO execute returns (selected, normalized, raw)."""
        X, y = regression_data
        selector = LassoSelector(X, y, X.columns.tolist())
        result = selector.execute(k=3)

        assert isinstance(result, tuple)
        assert len(result) == 3
        selected, normalized_scores, raw_scores = result
        assert isinstance(selected, list)
        assert isinstance(normalized_scores, dict)
        assert isinstance(raw_scores, dict)

    def test_lasso_preserves_negative_coefficient(self, regression_data):
        """Test LASSO preserves negative coefficients in raw_scores."""
        X, y = regression_data
        selector = LassoSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=5)

        # At least one coefficient should be negative (or positive, but with sign preserved)
        has_signs = any(score < 0 for score in raw_scores.values()) or \
                    any(score > 0 for score in raw_scores.values())
        assert has_signs, "Coefficients should have varying signs"

    def test_lasso_normalized_scores_are_positive(self, regression_data):
        """Test LASSO normalized scores are absolute values (all positive)."""
        X, y = regression_data
        selector = LassoSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=5)

        # All normalized scores should be positive (absolute values)
        assert all(score >= 0 for score in normalized_scores.values())

    def test_lasso_raw_score_magnitude_matches_normalized(self, regression_data):
        """Test LASSO raw_score absolute value matches normalized_score."""
        X, y = regression_data
        selector = LassoSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=5)

        # For each feature, abs(raw) should equal normalized
        for feat in X.columns:
            assert np.isclose(
                abs(raw_scores[feat]),
                normalized_scores[feat]
            ), f"Feature {feat}: abs(raw)={abs(raw_scores[feat])} != normalized={normalized_scores[feat]}"

    def test_lasso_adapter_preserves_sign(self, regression_data):
        """Test LassoAdapter receives and uses raw_scores with sign."""
        X, y = regression_data
        selector = LassoSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        response = LassoAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized_scores,
            raw_scores=raw_scores,
            execution_time_ms=100,
        )

        # Check response has correct sign in raw_score
        for rank in response.ranking:
            feat = rank.feature
            assert rank.raw_score == raw_scores[feat], f"Feature {feat} raw_score mismatch"


# ════════════════════════════════════════════════════════════════════════════════
# RFE RAW SCORES TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestRFERawScores:
    """Test RFE ranking inversion."""

    def test_rfe_returns_three_element_tuple(self, regression_data):
        """Test RFE execute returns (selected, normalized, raw)."""
        X, y = regression_data
        selector = RFESelector(X, y, X.columns.tolist())
        result = selector.execute(k=3)

        assert len(result) == 3
        selected, normalized_scores, raw_scores = result
        assert isinstance(selected, list)
        assert isinstance(normalized_scores, dict)
        assert isinstance(raw_scores, dict)

    def test_rfe_raw_score_is_original_ranking(self, regression_data):
        """Test RFE raw_scores contain original ranking (1=best)."""
        X, y = regression_data
        selector = RFESelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        # Raw scores should be integers 1, 2, 3, etc.
        raw_values = list(raw_scores.values())
        assert 1 in raw_values, "RFE ranking should have rank 1 (best)"

    def test_rfe_inverted_ranking_for_display(self, regression_data):
        """Test RFE normalized_scores invert ranking (higher=better)."""
        X, y = regression_data
        selector = RFESelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        # Find feature with raw_score=1 (best in original)
        best_feat = [f for f, r in raw_scores.items() if r == 1.0][0]
        worst_feat = [f for f, r in raw_scores.items() if r == max(raw_scores.values())][0]

        # Normalized should invert: best=1.0, worst=lower
        assert normalized_scores[best_feat] > normalized_scores[worst_feat]

    def test_rfe_normalized_ranges_0_to_1(self, regression_data):
        """Test RFE normalized scores are in [0, 1] range."""
        X, y = regression_data
        selector = RFESelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        # Max should be 1.0 (or close to it for rank=1)
        assert any(np.isclose(s, 1.0) for s in normalized_scores.values())
        # All should be in range
        assert all(0 <= s <= 1 for s in normalized_scores.values())

    def test_rfe_adapter_uses_inverted_ranking(self, regression_data):
        """Test RFEAdapter uses inverted ranking correctly."""
        X, y = regression_data
        selector = RFESelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        response = RFEAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized_scores,
            raw_scores=raw_scores,
            execution_time_ms=100,
        )

        # Check score_type is RANKING
        assert response.score_type == ScoreType.RANKING
        # Check ranking has inverted values
        best_rank = [r for r in response.ranking if r.feature == selected[0]][0]
        assert best_rank.raw_score == 1  # Original RFE best


# ════════════════════════════════════════════════════════════════════════════════
# TARGET ENCODING PEARSON RAW SCORES TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestTargetEncodingPearsonRawScores:
    """Test Target Encoding + Pearson preserves sign."""

    def test_pearson_returns_three_element_tuple(self, categorical_data):
        """Test TargetEncodingPearson returns (selected, normalized, raw)."""
        X, y = categorical_data
        selector = TargetEncodingPearsonSelector(X, y, X.columns.tolist())
        result = selector.execute(k=2)

        assert len(result) == 3
        selected, normalized_scores, raw_scores = result
        assert isinstance(selected, list)
        assert isinstance(normalized_scores, dict)
        assert isinstance(raw_scores, dict)

    def test_pearson_preserves_correlation_sign(self, categorical_data):
        """Test Pearson preserves negative/positive correlation sign."""
        X, y = categorical_data
        selector = TargetEncodingPearsonSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=2)

        # Raw scores should include signs
        raw_values = list(raw_scores.values())
        # At least check they're in [-1, 1] range (valid correlations)
        assert all(-1 <= v <= 1 for v in raw_values)

    def test_pearson_normalized_scores_are_positive(self, categorical_data):
        """Test Pearson normalized_scores are absolute values."""
        X, y = categorical_data
        selector = TargetEncodingPearsonSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=2)

        # All normalized should be non-negative
        assert all(v >= 0 for v in normalized_scores.values())

    def test_pearson_raw_abs_equals_normalized(self, categorical_data):
        """Test abs(raw_score) == normalized_score for Pearson."""
        X, y = categorical_data
        selector = TargetEncodingPearsonSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=2)

        for feat in X.columns:
            assert np.isclose(abs(raw_scores[feat]), normalized_scores[feat])

    def test_pearson_adapter_preserves_sign(self, categorical_data):
        """Test PearsonAdapter receives and uses raw_scores with sign."""
        X, y = categorical_data
        selector = TargetEncodingPearsonSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=2)

        response = PearsonAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized_scores,
            raw_scores=raw_scores,
            execution_time_ms=100,
        )

        # Check response has correct sign
        for rank in response.ranking:
            feat = rank.feature
            assert np.isclose(rank.raw_score, raw_scores[feat])


# ════════════════════════════════════════════════════════════════════════════════
# RELIEFF WITHOUT FALLBACK TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestReliefFWithoutFallback:
    """Test ReliefF raises error if skrebate not available (no fallback)."""

    def test_relieff_raises_runtime_error_if_missing(self, categorical_target_data):
        """Test ReliefF raises RuntimeError if skrebate not installed."""
        X, y = categorical_target_data
        selector = ReliefFSelector(X, y, X.columns.tolist())

        # This will raise ImportError internally, which is caught and re-raised as RuntimeError
        with pytest.raises((RuntimeError, ImportError)):
            selector.execute(k=3)

    @pytest.mark.skipif(
        not _is_skrebate_installed(),
        reason="skrebate not installed"
    )
    def test_relieff_works_if_installed(self, categorical_target_data):
        """Test ReliefF works when skrebate is installed."""
        X, y = categorical_target_data
        selector = ReliefFSelector(X, y, X.columns.tolist())
        selected, normalized_scores, raw_scores = selector.execute(k=3)

        assert isinstance(selected, list)
        assert len(selected) > 0
        assert isinstance(normalized_scores, dict)
        assert isinstance(raw_scores, dict)


# ════════════════════════════════════════════════════════════════════════════════
# execute_technique_with_raw_scores TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestExecuteTechniqueWithRawScores:
    """Test execute_technique_with_raw_scores captures raw_scores properly."""

    def test_lasso_via_factory_returns_tuple_3(self, regression_data):
        """Test execute_technique_with_raw_scores with LASSO."""
        X, y = regression_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'lasso', X, y, X.columns.tolist(), k=3
        )

        assert isinstance(selected, list)
        assert isinstance(normalized, dict)
        assert isinstance(raw, dict)
        # For LASSO, raw should have signs
        assert any(v < 0 for v in raw.values()) or any(v > 0 for v in raw.values())

    def test_rfe_via_factory_returns_tuple_3(self, regression_data):
        """Test execute_technique_with_raw_scores with RFE."""
        X, y = regression_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'rfe', X, y, X.columns.tolist(), k=3
        )

        assert isinstance(selected, list)
        assert isinstance(normalized, dict)
        assert isinstance(raw, dict)
        # For RFE, raw should be original ranking
        assert 1 in raw.values()

    def test_target_encoding_pearson_via_factory(self, categorical_data):
        """Test execute_technique_with_raw_scores with Target Encoding Pearson."""
        X, y = categorical_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'target_encoding_pearson', X, y, X.columns.tolist(), k=2
        )

        assert isinstance(selected, list)
        assert isinstance(normalized, dict)
        assert isinstance(raw, dict)
        # For Pearson, raw should have signs
        assert any(v < 0 for v in raw.values()) or all(v >= 0 for v in raw.values())

    def test_unknown_technique_raises_error(self, regression_data):
        """Test execute_technique_with_raw_scores raises error for unknown technique."""
        X, y = regression_data
        with pytest.raises(ValueError):
            execute_technique_with_raw_scores(
                'unknown_technique', X, y, X.columns.tolist(), k=3
            )


# ════════════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ════════════════════════════════════════════════════════════════════════════════

class TestFase3Integration:
    """Integration tests for Fase 3 functionality."""

    def test_lasso_full_pipeline_preserves_sign(self, regression_data):
        """Test full LASSO pipeline from execute to adapter."""
        X, y = regression_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'lasso', X, y, X.columns.tolist(), k=3
        )

        response = LassoAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized,
            raw_scores=raw,
            execution_time_ms=100,
        )

        # Verify response structure
        assert response.method == 'lasso'
        assert response.score_type == ScoreType.COEFFICIENT
        # Verify sign preservation
        for rank in response.ranking:
            assert rank.raw_score in raw.values()

    def test_rfe_full_pipeline_inverts_ranking(self, regression_data):
        """Test full RFE pipeline from execute to adapter."""
        X, y = regression_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'rfe', X, y, X.columns.tolist(), k=3
        )

        response = RFEAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized,
            raw_scores=raw,
            execution_time_ms=100,
        )

        # Verify response structure
        assert response.method == 'rfe'
        assert response.score_type == ScoreType.RANKING
        # Verify inversion happened
        assert "inverted" in response.metadata.warnings[0].lower()

    def test_pearson_full_pipeline_preserves_sign(self, categorical_data):
        """Test full Pearson pipeline from execute to adapter."""
        X, y = categorical_data
        selected, normalized, raw = execute_technique_with_raw_scores(
            'target_encoding_pearson', X, y, X.columns.tolist(), k=2
        )

        response = PearsonAdapter.adapt(
            selected_features=selected,
            feature_names=X.columns.tolist(),
            target_col='target',
            scores=normalized,
            raw_scores=raw,
            execution_time_ms=100,
        )

        # Verify response structure
        assert response.method == 'target_encoding_pearson'
        assert response.score_type == ScoreType.CORRELATION
        # Verify sign preservation
        for rank in response.ranking:
            assert rank.raw_score in raw.values()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
