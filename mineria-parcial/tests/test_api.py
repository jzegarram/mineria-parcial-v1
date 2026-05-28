"""Test Feature Selection API endpoints."""

import pytest
from io import BytesIO
import json


class TestHealthAndInfo:
    """Health check and info endpoints."""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] in ["healthy", "unhealthy"]

    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "techniques" in data
        assert data["techniques"] == 14


class TestTechniques:
    """Feature selection techniques endpoints."""

    def test_list_all_techniques(self, client):
        response = client.get("/api/v1/techniques")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 14
        assert len(data["techniques"]) == 14
        assert "grouped_by_input_output" in data

    def test_technique_grouping(self, client):
        response = client.get("/api/v1/techniques")
        data = response.json()
        grouped = data["grouped_by_input_output"]

        assert len(grouped["numerical->numerical"]) == 3
        assert len(grouped["numerical->categorical"]) == 4
        assert len(grouped["categorical->numerical"]) == 3
        assert len(grouped["categorical->categorical"]) == 4

    def test_get_technique_details(self, client):
        response = client.get("/api/v1/techniques/lasso")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "lasso"
        assert "mathematical_model" in data
        assert "conditions_of_use" in data
        assert "pros" in data
        assert "cons" in data

    def test_get_invalid_technique(self, client):
        response = client.get("/api/v1/techniques/invalid_technique")
        assert response.status_code == 404


class TestDatasetUpload:
    """Dataset upload and validation."""

    def test_upload_valid_dataset(self, client, sample_csv):
        csv_file = ("test.csv", BytesIO(sample_csv.encode()), "text/csv")
        response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

        assert response.status_code == 200
        data = response.json()
        assert "dataset_id" in data
        assert data["status"] == "success"
        assert data["shape"] == [3, 4]

    def test_upload_empty_file(self, client):
        empty_csv = ""
        csv_file = ("empty.csv", BytesIO(empty_csv.encode()), "text/csv")
        response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

        assert response.status_code == 400

    def test_upload_small_dataset(self, client):
        small_csv = "col1,col2\n1,2"
        csv_file = ("small.csv", BytesIO(small_csv.encode()), "text/csv")
        response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

        assert response.status_code == 400


class TestDatasetExploration:
    """Dataset statistics and exploration."""

    def test_get_dataset_preview(self, client, sample_csv, uploaded_dataset):
        dataset_id = uploaded_dataset
        response = client.get(f"/api/v1/datasets/{dataset_id}/preview")

        assert response.status_code == 200
        data = response.json()
        assert data["dataset_id"] == dataset_id
        assert "memory_usage_mb" in data

    def test_get_dataset_statistics(self, client, uploaded_dataset):
        dataset_id = uploaded_dataset
        response = client.get(f"/api/v1/datasets/{dataset_id}/statistics")

        assert response.status_code == 200
        data = response.json()
        assert data["total_rows"] > 0
        assert data["total_columns"] > 0
        assert "numerical_columns" in data
        assert "categorical_columns" in data
        assert "missing_values" in data

    def test_get_dataset_quality_report(self, client, uploaded_dataset):
        dataset_id = uploaded_dataset
        response = client.get(f"/api/v1/datasets/{dataset_id}/quality-report")

        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "preprocessing_suggestions" in data

    def test_nonexistent_dataset(self, client):
        response = client.get("/api/v1/datasets/nonexistent/statistics")
        assert response.status_code == 404


class TestTechniqueRecommendation:
    """Technique recommendation based on data."""

    def test_recommend_techniques(self, client, uploaded_dataset):
        response = client.post(
            "/api/v1/techniques/recommend",
            params={"dataset_id": uploaded_dataset, "target_variable": "quantity"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "recommended_techniques" in data
        assert len(data["recommended_techniques"]) > 0
        assert "input_type" in data
        assert "output_type" in data

    def test_recommend_invalid_target(self, client, uploaded_dataset):
        response = client.post(
            "/api/v1/techniques/recommend",
            params={"dataset_id": uploaded_dataset, "target_variable": "nonexistent"}
        )

        assert response.status_code == 400


class TestAnalysisExecution:
    """Feature selection analysis execution."""

    def test_execute_analysis(self, client, uploaded_dataset):
        request_data = {
            "dataset_id": uploaded_dataset,
            "technique": "decision_trees_numeric",
            "target_variable": "quantity",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "queued"

    def test_execute_with_invalid_technique(self, client, uploaded_dataset):
        request_data = {
            "dataset_id": uploaded_dataset,
            "technique": "invalid_technique",
            "target_variable": "quantity",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 400

    def test_execute_with_invalid_dataset(self, client):
        request_data = {
            "dataset_id": "nonexistent",
            "technique": "lasso",
            "target_variable": "target",
            "n_features_to_select": 5
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 404


class TestJobManagement:
    """Job status and results tracking."""

    def test_get_job_status(self, client, uploaded_dataset):
        request_data = {
            "dataset_id": uploaded_dataset,
            "technique": "decision_trees_numeric",
            "target_variable": "quantity",
            "n_features_to_select": 2
        }

        exec_response = client.post("/api/v1/analysis/execute", json=request_data)
        job_id = exec_response.json()["job_id"]

        status_response = client.get(f"/api/v1/analysis/jobs/{job_id}")
        assert status_response.status_code == 200
        data = status_response.json()
        assert data["job_id"] == job_id
        assert data["status"] in ["pending", "processing", "completed", "failed"]

    def test_get_nonexistent_job(self, client):
        response = client.get("/api/v1/analysis/jobs/nonexistent_job")
        assert response.status_code == 404


class TestAPIDocumentation:
    """API documentation endpoints."""

    def test_api_docs_accessible(self, client):
        response = client.get("/api/docs")
        assert response.status_code == 200

    def test_openapi_json_accessible(self, client):
        response = client.get("/api/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "paths" in data
        assert "components" in data
