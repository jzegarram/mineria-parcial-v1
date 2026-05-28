"""Tests for Fase 4 - Improved Categorical Feature Handling."""

import pytest
import pandas as pd
import numpy as np
from app.feature_selection.validator import infer_input_type, infer_target_type
from app.feature_selection.normalized_response import InputType, TargetType
from app.feature_selection.engine import FeatureSelectionEngine


class TestImprovedCategoricalDetection:
    """Test improved categorical feature detection."""

    def test_infer_input_type_with_categorical_mask_all_categorical(self):
        """Test infer_input_type with categorical_mask for all categorical data."""
        X = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})  # Encoded as numerical
        categorical_mask = ['a', 'b']  # But originally categorical

        input_type = infer_input_type(X, categorical_mask=categorical_mask)
        assert input_type == InputType.CATEGORICAL

    def test_infer_input_type_with_categorical_mask_all_numerical(self):
        """Test infer_input_type with categorical_mask for all numerical data."""
        X = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
        categorical_mask = []  # All numerical

        input_type = infer_input_type(X, categorical_mask=categorical_mask)
        assert input_type == InputType.NUMERICAL

    def test_infer_input_type_with_categorical_mask_mixed(self):
        """Test infer_input_type with categorical_mask for mixed data."""
        X = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6], 'c': [7, 8, 9]})
        categorical_mask = ['a']  # One categorical, two numerical

        input_type = infer_input_type(X, categorical_mask=categorical_mask)
        assert input_type == InputType.MIXED

    def test_infer_input_type_fallback_without_mask(self):
        """Test infer_input_type fallback when mask not provided."""
        X = pd.DataFrame({'a': ['x', 'y', 'z'], 'b': [1, 2, 3]})  # With object dtype

        input_type = infer_input_type(X, categorical_mask=None)
        assert input_type == InputType.MIXED

    def test_infer_input_type_fallback_object_only(self):
        """Test infer_input_type fallback for object dtype only."""
        X = pd.DataFrame({'a': ['x', 'y', 'z'], 'b': ['p', 'q', 'r']})

        input_type = infer_input_type(X, categorical_mask=None)
        assert input_type == InputType.CATEGORICAL


class TestEngineWithCategoricalData:
    """Test FeatureSelectionEngine with categorical data."""

    def test_engine_recognizes_categorical_features(self):
        """Test engine correctly recognizes categorical features."""
        # Create data with categorical columns
        X = pd.DataFrame({
            'color': ['red', 'blue', 'green', 'red', 'blue'],
            'size': ['small', 'large', 'small', 'large', 'medium'],
            'num_feat': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        y = pd.Series([10, 20, 15, 25, 18], dtype='float64')

        df = X.copy()
        df['target'] = y

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # Check categorical mask was detected
        assert 'color' in engine.categorical_mask
        assert 'size' in engine.categorical_mask
        assert 'num_feat' not in engine.categorical_mask

    def test_engine_uses_categorical_mask_for_validation(self):
        """Test engine uses categorical_mask for input type validation."""
        from app.feature_selection.validator import infer_input_type

        X = pd.DataFrame({
            'color': ['red', 'blue', 'green', 'red', 'blue'],  # Encoded as 0,1,2...
            'size': ['small', 'large', 'small', 'large', 'medium'],  # Encoded as 0,1...
        })
        y = pd.Series([10, 20, 15, 25, 18], dtype='float64')

        df = X.copy()
        df['target'] = y

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # Without categorical_mask, encoded data looks all numerical
        input_type_without_mask = infer_input_type(engine.X, categorical_mask=None)
        assert input_type_without_mask == InputType.NUMERICAL

        # With categorical_mask, correctly identified as categorical
        input_type_with_mask = infer_input_type(engine.X, categorical_mask=engine.categorical_mask)
        assert input_type_with_mask == InputType.CATEGORICAL

    def test_target_encoding_pearson_with_categorical_features(self):
        """Test target_encoding_pearson technique with categorical features."""
        np.random.seed(42)
        X = pd.DataFrame({
            'color': np.random.choice(['red', 'blue', 'green'], 100),
            'size': np.random.choice(['small', 'large'], 100),
        })
        y = pd.Series(np.random.rand(100), dtype='float64')

        df = X.copy()
        df['target'] = y

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # Execute target_encoding_pearson
        try:
            result = engine.execute_analysis_normalized(
                technique='target_encoding_pearson', k=1
            )
            assert result.method == 'target_encoding_pearson'
            assert len(result.selected_features) > 0
        except ValueError as e:
            pytest.fail(f"target_encoding_pearson should work with categorical features: {e}")


class TestCategoricalMaskPreservation:
    """Test that categorical information is preserved through pipeline."""

    def test_categorical_mask_preserved_in_engine(self):
        """Test categorical_mask is properly preserved in engine."""
        df = pd.DataFrame({
            'cat1': ['a', 'b', 'c', 'a', 'b'],
            'cat2': ['x', 'y', 'x', 'y', 'x'],
            'num1': [1.0, 2.0, 3.0, 4.0, 5.0],
            'target': [10, 20, 15, 25, 18]
        })

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # Verify categorical mask
        assert set(engine.categorical_mask) == {'cat1', 'cat2'}
        assert 'num1' not in engine.categorical_mask

    def test_categorical_info_used_in_input_type_detection(self):
        """Test categorical info is used in input type detection."""
        df = pd.DataFrame({
            'cat_feat': ['a', 'b', 'c', 'a', 'b'],
            'num_feat': [1, 2, 3, 4, 5],
            'target': [10, 20, 15, 25, 18]
        })

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # After encoding, X has int64 columns, but categorical_mask should tell us the truth
        assert engine.categorical_mask == ['cat_feat']
        # X is encoded, so it's all numeric now
        assert all(engine.X[col].dtype in ['int64', 'float64'] for col in engine.X.columns)


class TestMixedTypeDataHandling:
    """Test handling of mixed numerical and categorical data."""

    def test_mixed_data_classification(self):
        """Test classification with mixed data types."""
        np.random.seed(42)
        df = pd.DataFrame({
            'num_feat1': np.random.rand(50),
            'num_feat2': np.random.rand(50),
            'cat_feat1': np.random.choice(['A', 'B', 'C'], 50),
            'cat_feat2': np.random.choice(['X', 'Y'], 50),
            'target': np.random.choice([0, 1], 50)
        })

        engine = FeatureSelectionEngine(df, 'target', task_type='classification')

        # Should detect as MIXED
        from app.feature_selection.validator import infer_input_type
        input_type = infer_input_type(engine.X, categorical_mask=engine.categorical_mask)
        assert input_type.value == 'mixed'

    def test_mixed_data_regression(self):
        """Test regression with mixed data types."""
        np.random.seed(42)
        df = pd.DataFrame({
            'num_feat1': np.random.rand(50),
            'cat_feat1': np.random.choice(['A', 'B'], 50),
            'target': np.random.rand(50)
        })

        engine = FeatureSelectionEngine(df, 'target', task_type='regression')

        # Should detect as MIXED
        from app.feature_selection.validator import infer_input_type
        input_type = infer_input_type(engine.X, categorical_mask=engine.categorical_mask)
        assert input_type.value == 'mixed'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
