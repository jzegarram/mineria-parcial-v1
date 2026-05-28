"""Tests for Fase 6 - Export Functionality."""

import pytest
import pandas as pd
import numpy as np
from io import BytesIO
from fastapi.testclient import TestClient
from app.main import app
import json
import csv

client = TestClient(app)


@pytest.fixture
def sample_csv_data():
    """Create sample CSV data."""
    data = {
        'feature_1': np.random.rand(30),
        'feature_2': np.random.rand(30),
        'feature_3': np.random.rand(30),
        'feature_4': np.random.rand(30),
        'target': np.random.choice([0, 1], 30)
    }
    df = pd.DataFrame(data)
    csv_string = df.to_csv(index=False)
    return csv_string.encode('utf-8')


class TestExportEndpoints:
    """Test export endpoints."""

    def test_export_reduced_dataset_csv(self, sample_csv_data):
        """Test export reduced dataset as CSV."""
        response = client.post(
            "/api/export/reduced-dataset",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "task_type": "classification",
                "format": "csv"
            }
        )

        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")

        # Check content is valid CSV
        content = response.content.decode('utf-8')
        lines = content.strip().split('\n')
        assert len(lines) > 1  # Header + data rows

    def test_export_reduced_dataset_json(self, sample_csv_data):
        """Test export reduced dataset as JSON."""
        response = client.post(
            "/api/export/reduced-dataset",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "rfe",
                "k": 2,
                "format": "json"
            }
        )

        assert response.status_code == 200
        assert "application/json" in response.headers.get("content-type", "")

        # Check content is valid JSON
        content = response.content.decode('utf-8')
        data = json.loads(content)
        assert isinstance(data, list)
        assert len(data) > 0

    def test_export_feature_ranking_csv(self, sample_csv_data):
        """Test export feature ranking as CSV."""
        response = client.post(
            "/api/export/feature-importance",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "format": "csv"
            }
        )

        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")

        # Parse CSV content
        content = response.content.decode('utf-8')
        lines = content.strip().split('\n')
        assert 'rank' in lines[0].lower()
        assert 'feature' in lines[0].lower()

    def test_export_feature_ranking_json(self, sample_csv_data):
        """Test export feature ranking as JSON."""
        response = client.post(
            "/api/export/feature-importance",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "rfe",
                "k": 2,
                "format": "json"
            }
        )

        assert response.status_code == 200
        assert "application/json" in response.headers.get("content-type", "")

        # Check JSON structure
        content = response.content.decode('utf-8')
        data = json.loads(content)
        assert isinstance(data, list)
        assert len(data) > 0
        assert 'rank' in data[0]
        assert 'feature' in data[0]
        assert 'raw_score' in data[0]
        assert 'normalized_score' in data[0]

    def test_export_analysis_summary(self, sample_csv_data):
        """Test export analysis summary."""
        response = client.post(
            "/api/export/analysis-summary",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "task_type": "classification"
            }
        )

        assert response.status_code == 200
        assert "application/json" in response.headers.get("content-type", "")

        # Parse JSON content
        content = response.content.decode('utf-8')
        summary = json.loads(content)

        # Check structure
        assert 'dataset_info' in summary
        assert 'analysis_config' in summary
        assert 'results' in summary
        assert 'feature_ranking' in summary

        # Check dataset info
        assert summary['dataset_info']['rows'] == 30
        assert summary['dataset_info']['target_column'] == 'target'

        # Check analysis config
        assert summary['analysis_config']['technique'] == 'lasso'

        # Check results
        assert 'selected_features' in summary['results']
        assert 'num_selected' in summary['results']

    def test_export_missing_target_column(self, sample_csv_data):
        """Test error when target_column missing."""
        response = client.post(
            "/api/export/reduced-dataset",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "technique": "lasso",
                "k": 2
            }
        )

        assert response.status_code == 400

    def test_export_different_techniques(self, sample_csv_data):
        """Test export with different techniques."""
        techniques = ['lasso', 'rfe', 'decision_trees_classifier']

        for technique in techniques:
            response = client.post(
                "/api/export/reduced-dataset",
                files={"file": ("test.csv", BytesIO(sample_csv_data))},
                data={
                    "target_column": "target",
                    "technique": technique,
                    "k": 1,
                    "format": "csv"
                }
            )

            assert response.status_code == 200, f"Failed for technique: {technique}"

    def test_export_reduces_dimensions(self, sample_csv_data):
        """Test that export actually reduces dataset dimensions."""
        response = client.post(
            "/api/export/reduced-dataset",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 1,  # Select only 1 feature
                "format": "csv"
            }
        )

        assert response.status_code == 200

        # Parse CSV to count columns
        content = response.content.decode('utf-8')
        lines = content.strip().split('\n')
        header = lines[0].split(',')

        # Should have selected feature + target = 2 columns
        assert len(header) <= 3  # At most 3 (original has 5 features + 1 target)

    def test_export_preserves_data_integrity(self, sample_csv_data):
        """Test that export preserves target values."""
        response = client.post(
            "/api/export/reduced-dataset",
            files={"file": ("test.csv", BytesIO(sample_csv_data))},
            data={
                "target_column": "target",
                "technique": "lasso",
                "k": 2,
                "format": "json"
            }
        )

        assert response.status_code == 200

        # Parse JSON
        content = response.content.decode('utf-8')
        data = json.loads(content)

        # Check that target values are preserved
        assert all('target' in row for row in data)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
