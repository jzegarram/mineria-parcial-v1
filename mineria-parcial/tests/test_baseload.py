"""
Test suite for BASELOAD integrity.

Validates that all 14 advanced feature selection techniques are properly defined,
organized, and functional.
"""

import pytest
from app.technique_metadata import (
    TECHNIQUES_REGISTRY,
    get_technique_metadata,
    get_all_techniques_metadata,
    get_techniques_by_types
)
from app.feature_selection.techniques_implementation import TECHNIQUE_CLASSES


class TestBaseload14Techniques:
    """Validate exactly 14 advanced techniques."""

    def test_baseload_count(self):
        """BASELOAD must have exactly 14 techniques."""
        assert len(TECHNIQUES_REGISTRY) == 14, \
            f"Expected 14 techniques, found {len(TECHNIQUES_REGISTRY)}"

    def test_all_techniques_implemented(self):
        """All 14 techniques must have implementation classes."""
        assert len(TECHNIQUE_CLASSES) == 14, \
            f"Expected 14 implementations, found {len(TECHNIQUE_CLASSES)}"

        for tech_id in TECHNIQUES_REGISTRY.keys():
            assert tech_id in TECHNIQUE_CLASSES, \
                f"Technique '{tech_id}' has no implementation class"

    def test_no_classical_techniques(self):
        """BASELOAD must NOT include classical techniques."""
        classical_ids = ['pearson', 'spearman', 'anova', 'chi2', 'f_score']

        for classical_id in classical_ids:
            assert classical_id not in TECHNIQUES_REGISTRY, \
                f"Classical technique '{classical_id}' found in baseload"


class TestBaseloadOrganization:
    """Validate 4-category organization: 3+4+3+4=14."""

    def test_numerical_to_numerical_3(self):
        """3 techniques: Numérica → Numérica."""
        techniques = get_techniques_by_types('numerical', 'numerical')
        assert len(techniques) == 3, \
            f"Expected 3 for numerical→numerical, got {len(techniques)}"

        expected_ids = {'lasso', 'rfe', 'decision_trees_numeric'}
        actual_ids = set(techniques.keys())
        assert actual_ids == expected_ids, \
            f"Expected {expected_ids}, got {actual_ids}"

    def test_numerical_to_categorical_4(self):
        """4 techniques: Numérica → Categórica."""
        techniques = get_techniques_by_types('numerical', 'categorical')
        assert len(techniques) == 4, \
            f"Expected 4 for numerical→categorical, got {len(techniques)}"

        expected_ids = {
            'decision_trees_classifier',
            'random_forest_classifier',
            'xgboost_classifier',
            'mutual_info_classif'
        }
        actual_ids = set(techniques.keys())
        assert actual_ids == expected_ids, \
            f"Expected {expected_ids}, got {actual_ids}"

    def test_categorical_to_numerical_3(self):
        """3 techniques: Categórica → Numérica."""
        techniques = get_techniques_by_types('categorical', 'numerical')
        assert len(techniques) == 3, \
            f"Expected 3 for categorical→numerical, got {len(techniques)}"

        expected_ids = {
            'catboost',
            'target_encoding_pearson',
            'decision_trees_regressor'
        }
        actual_ids = set(techniques.keys())
        assert actual_ids == expected_ids, \
            f"Expected {expected_ids}, got {actual_ids}"

    def test_categorical_to_categorical_4(self):
        """4 techniques: Categórica → Categórica."""
        techniques = get_techniques_by_types('categorical', 'categorical')
        assert len(techniques) == 4, \
            f"Expected 4 for categorical→categorical, got {len(techniques)}"

        expected_ids = {
            'decision_trees_classifier_cat',
            'relieff',
            'mutual_info_classif_cat',
            'random_forest_classifier_cat'
        }
        actual_ids = set(techniques.keys())
        assert actual_ids == expected_ids, \
            f"Expected {expected_ids}, got {actual_ids}"

    def test_total_sum_is_14(self):
        """Sum of all categories = 14."""
        totals = sum([
            len(get_techniques_by_types('numerical', 'numerical')),
            len(get_techniques_by_types('numerical', 'categorical')),
            len(get_techniques_by_types('categorical', 'numerical')),
            len(get_techniques_by_types('categorical', 'categorical')),
        ])
        assert totals == 14


class TestTechniqueMetadata:
    """Validate metadata completeness for all 14 techniques."""

    def test_all_techniques_have_metadata(self):
        """All techniques must have complete metadata."""
        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            assert meta.id == tech_id
            assert meta.name
            assert meta.description
            assert meta.mathematical_model
            assert meta.complexity
            assert meta.conditions_of_use
            assert len(meta.pros) > 0
            assert len(meta.cons) > 0

    def test_metadata_required_fields(self):
        """Each metadata must have all required fields."""
        required = {
            'id', 'name', 'description', 'suitable_for_input', 'suitable_for_output',
            'mathematical_model', 'complexity', 'execution_time_seconds', 'parameters',
            'conditions_of_use', 'pros', 'cons', 'reference'
        }

        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            meta_dict = meta.dict()
            assert set(meta_dict.keys()) == required, \
                f"Technique '{tech_id}' missing fields"

    def test_valid_input_output_types(self):
        """All techniques have valid input/output types."""
        valid_types = {'numerical', 'categorical'}

        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            assert meta.suitable_for_input in valid_types, \
                f"'{tech_id}' has invalid input type"
            assert meta.suitable_for_output in valid_types, \
                f"'{tech_id}' has invalid output type"

    def test_parameters_dict_not_empty(self):
        """All techniques must have at least one parameter."""
        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            assert isinstance(meta.parameters, dict)
            assert len(meta.parameters) > 0, \
                f"'{tech_id}' has no parameters"

    def test_mathematical_models_present(self):
        """All techniques must have mathematical model documented."""
        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            assert len(meta.mathematical_model) > 10, \
                f"'{tech_id}' has incomplete mathematical model"
            assert any(char in meta.mathematical_model for char in ['(', ')', '∑', '×', '+', '-', '=']), \
                f"'{tech_id}' mathematical model looks incomplete"

    def test_conditions_of_use_comprehensive(self):
        """Conditions of use must include checkmarks and details."""
        for tech_id, meta in TECHNIQUES_REGISTRY.items():
            assert '✓' in meta.conditions_of_use or '✗' in meta.conditions_of_use, \
                f"'{tech_id}' conditions lack detail"


class TestTechniqueAccessor:
    """Test functions to access techniques."""

    def test_get_technique_metadata_valid(self):
        """get_technique_metadata returns correct metadata."""
        meta = get_technique_metadata('lasso')
        assert meta.id == 'lasso'
        assert 'LASSO' in meta.name

    def test_get_technique_metadata_invalid(self):
        """get_technique_metadata raises for invalid technique."""
        with pytest.raises(ValueError):
            get_technique_metadata('nonexistent')

    def test_get_all_techniques_metadata(self):
        """get_all_techniques_metadata returns all 14."""
        all_meta = get_all_techniques_metadata()
        assert len(all_meta) == 14
        assert all(isinstance(v.dict(), dict) for v in all_meta.values())


class TestTechniqueImplementation:
    """Test that implementations can be executed."""

    def test_all_techniques_are_executable(self):
        """All 14 techniques have executable classes."""
        for tech_id in TECHNIQUES_REGISTRY.keys():
            assert tech_id in TECHNIQUE_CLASSES, \
                f"'{tech_id}' has no implementation"

            cls = TECHNIQUE_CLASSES[tech_id]
            assert hasattr(cls, 'execute'), \
                f"'{tech_id}' implementation missing execute() method"

    def test_technique_ids_match_between_layers(self):
        """Technique IDs must match between metadata and implementation."""
        metadata_ids = set(TECHNIQUES_REGISTRY.keys())
        implementation_ids = set(TECHNIQUE_CLASSES.keys())

        assert metadata_ids == implementation_ids, \
            f"Mismatch between layers. " \
            f"Only in metadata: {metadata_ids - implementation_ids}. " \
            f"Only in implementation: {implementation_ids - metadata_ids}"


# ════════════════════════════════════════════════════════════════════════════════
# QUICK SMOKE TEST
# ════════════════════════════════════════════════════════════════════════════════

def test_baseload_smoke():
    """Quick validation: 14 techniques properly organized."""
    # Count
    assert len(TECHNIQUES_REGISTRY) == 14

    # Organization
    org = {
        "numerical->numerical": len(get_techniques_by_types('numerical', 'numerical')),
        "numerical->categorical": len(get_techniques_by_types('numerical', 'categorical')),
        "categorical->numerical": len(get_techniques_by_types('categorical', 'numerical')),
        "categorical->categorical": len(get_techniques_by_types('categorical', 'categorical')),
    }

    assert org["numerical->numerical"] == 3
    assert org["numerical->categorical"] == 4
    assert org["categorical->numerical"] == 3
    assert org["categorical->categorical"] == 4
    assert sum(org.values()) == 14

    # All have implementations
    assert len(TECHNIQUE_CLASSES) == 14

    # All have metadata
    all_meta = get_all_techniques_metadata()
    assert len(all_meta) == 14

    print("✓ BASELOAD VALIDATION: 14 advanced techniques ready (3+4+3+4)")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
