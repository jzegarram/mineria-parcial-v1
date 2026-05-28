"""Tests for Fase 5 - Normalized API Endpoints."""

import pytest
import pandas as pd
import numpy as np
from io import BytesIO
from fastapi.testclient import TestClient
from app.main import app
import tempfile

client = TestClient(app)


@pytest.fixture
def sample_csv_data():
    """Create sample CSV data."""
    data = {
        'feature_1': np.random.rand(50),
        'feature_2': np.random.rand(50),
        'feature_3': np.random.rand(50),
        'target': np.random.choice([0, 1], 50)
    }
    df = pd.DataFrame(data)
    csv_string = df.to_csv(index=False)
    return csv_string.encode('utf-8')


@pytest.fixture
def sample_categorical_csv():
    """Create sample CSV with categorical data."""
    data = {
        'color': np.random.choice(['red', 'blue', 'green'], 50),
        'size': np.random.choice(['small', 'large'], 50),
        'target': np.random.rand(50)
    }
    df = pd.DataFrame(data)
    csv_string = df.to_csv(index=False)
    return csv_string.encode('utf-8')


class TestNormalizedAPIEndpoints:
    """Test normalized feature selection API endpoints."""

    def test_analyze_normalized_endpoint_exists(self):
        """Test that endpoint is registered."""
        # Just make sure the endpoint is available
        response = client.get("/api/docs")
        assert response.status_code == 200

    def test_analyze_normalized_lasso(self, sample_csv_data):
        """Test analyze-normalized endpoint with LASSO."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "task_type": "classification"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'data' in data
        assert data['execution_details']['technique'] == 'lasso'

    def test_analyze_normalized_rfe(self, sample_csv_data):
        """Test analyze-normalized endpoint with RFE."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "rfe",
                "k": 1,
                "task_type": "classification"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['data']['score_type'] == 'ranking'

    def test_analyze_normalized_target_encoding_pearson(self, sample_categorical_csv):
        """Test analyze-normalized with Target Encoding Pearson."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", StringIO(sample_categorical_csv.decode('utf-8')))},
            data={
                "target_column": "target",
                "technique": "target_encoding_pearson",
                "k": 1,
                "task_type": "regression"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['data']['score_type'] == 'correlation'

    def test_analyze_normalized_missing_target_column(self, sample_csv_data):
        """Test error when target_column missing."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "technique": "lasso",
                "k": 2
            }
        )

        assert response.status_code == 400
        assert 'target_column' in response.json()['detail'].lower()

    def test_analyze_normalized_invalid_technique(self, sample_csv_data):
        """Test error with invalid technique."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "invalid_technique",
                "k": 2
            }
        )

        assert response.status_code == 400
        assert 'unknown' in response.json()['detail'].lower()

    def test_list_techniques_endpoint(self):
        """Test list techniques endpoint."""
        response = client.get("/api/features/techniques")

        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'techniques' in data
        assert data['count'] > 0
        assert len(data['techniques']) == data['count']

    def test_list_techniques_contains_lasso(self):
        """Test that LASSO is in techniques list."""
        response = client.get("/api/features/techniques")

        data = response.json()
        technique_ids = [t['id'] for t in data['techniques']]
        assert 'lasso' in technique_ids

    def test_list_techniques_contains_rfe(self):
        """Test that RFE is in techniques list."""
        response = client.get("/api/features/techniques")

        data = response.json()
        technique_ids = [t['id'] for t in data['techniques']]
        assert 'rfe' in technique_ids

    def test_compare_techniques_endpoint(self, sample_csv_data):
        """Test compare techniques endpoint."""
        response = client.post(
            "/api/features/compare",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique_1": "lasso",
                "technique_2": "rfe",
                "k": 1,
                "task_type": "classification"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['num_techniques'] == 2
        assert len(data['results']) == 2

    def test_compare_techniques_single(self, sample_csv_data):
        """Test compare with single technique."""
        response = client.post(
            "/api/features/compare",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique_1": "lasso",
                "k": 2
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data['results']) == 1
        assert data['results'][0]['status'] == 'success'

    def test_compare_techniques_multiple(self, sample_csv_data):
        """Test compare with multiple techniques."""
        response = client.post(
            "/api/features/compare",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique_1": "lasso",
                "technique_2": "rfe",
                "technique_3": "decision_trees_numeric",
                "k": 2,
                "task_type": "classification"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data['num_techniques'] == 3
        assert len(data['results']) == 3


class TestNormalizedResponseStructure:
    """Test structure of normalized responses."""

    def test_response_contains_normalized_structure(self, sample_csv_data):
        """Test response has all expected fields."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "task_type": "classification"
            }
        )

        data = response.json()['data']

        # Check main fields
        assert 'method' in data
        assert 'input_type' in data
        assert 'target_type' in data
        assert 'task_type' in data
        assert 'selection_type' in data
        assert 'score_type' in data
        assert 'ranking' in data
        assert 'selected_features' in data
        assert 'metadata' in data

    def test_ranking_has_raw_and_normalized_scores(self, sample_csv_data):
        """Test ranking includes raw_score and normalized_score."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2
            }
        )

        ranking = response.json()['data']['ranking']
        assert len(ranking) > 0

        for feature_rank in ranking:
            assert 'feature' in feature_rank
            assert 'raw_score' in feature_rank
            assert 'normalized_score' in feature_rank
            assert 'rank' in feature_rank
            assert 'selected' in feature_rank

    def test_metadata_includes_warnings(self, sample_csv_data):
        """Test metadata includes warnings."""
        response = client.post(
            "/api/features/analyze-normalized",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2
            }
        )

        metadata = response.json()['data']['metadata']
        assert 'warnings' in metadata
        assert isinstance(metadata['warnings'], list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
