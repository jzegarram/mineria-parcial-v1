"""
Comprehensive tests for all 14 advanced feature selection techniques.

Each technique is tested with its ideal dataset:
- Numerical→Numerical (3): LASSO, RFE, Decision Trees
- Numerical→Categorical (4): Decision Trees, Random Forest, XGBoost, Mutual Information
- Categorical→Numerical (3): CatBoost, Target Encoding, Decision Trees
- Categorical→Categorical (4): Decision Trees, ReliefF, Mutual Information, Random Forest
"""

import pytest
from io import BytesIO


# ════════════════════════════════════════════════════════════════════════════════
# NUMÉRICA → NUMÉRICA (REGRESSION)
# ════════════════════════════════════════════════════════════════════════════════

class TestNumericalNumerical:
    """Tests for Numerical → Numerical techniques."""

    def test_lasso_regression(self, client, uploaded_numeric_numeric):
        """Test LASSO regression on numeric_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_numeric,
            "technique": "lasso",
            "target_variable": "final_salary",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "queued"

    def test_rfe_regression(self, client, uploaded_numeric_numeric):
        """Test RFE (Recursive Feature Elimination) on numeric_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_numeric,
            "technique": "rfe",
            "target_variable": "final_salary",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_decision_trees_numeric(self, client, uploaded_numeric_numeric):
        """Test Decision Trees regression on numeric_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_numeric,
            "technique": "decision_trees_numeric",
            "target_variable": "final_salary",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data


# ════════════════════════════════════════════════════════════════════════════════
# NUMÉRICA → CATEGÓRICA (CLASSIFICATION)
# ════════════════════════════════════════════════════════════════════════════════

class TestNumericalCategorical:
    """Tests for Numerical → Categorical techniques."""

    def test_decision_trees_classifier(self, client, uploaded_numeric_categorical):
        """Test Decision Trees classification on numeric_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_categorical,
            "technique": "decision_trees_classifier",
            "target_variable": "final_grade",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_random_forest_classifier(self, client, uploaded_numeric_categorical):
        """Test Random Forest classification on numeric_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_categorical,
            "technique": "random_forest_classifier",
            "target_variable": "final_grade",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_xgboost_classifier(self, client, uploaded_numeric_categorical):
        """Test XGBoost classification on numeric_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_categorical,
            "technique": "xgboost_classifier",
            "target_variable": "final_grade",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_mutual_info_classif(self, client, uploaded_numeric_categorical):
        """Test Mutual Information classification on numeric_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_numeric_categorical,
            "technique": "mutual_info_classif",
            "target_variable": "final_grade",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data


# ════════════════════════════════════════════════════════════════════════════════
# CATEGÓRICA → NUMÉRICA (REGRESSION WITH CATEGORICAL FEATURES)
# ════════════════════════════════════════════════════════════════════════════════

class TestCategoricalNumerical:
    """Tests for Categorical → Numerical techniques."""

    def test_catboost(self, client, uploaded_categorical_numeric):
        """Test CatBoost on categorical_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_numeric,
            "technique": "catboost",
            "target_variable": "annual_revenue",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_target_encoding_pearson(self, client, uploaded_categorical_numeric):
        """Test Target Encoding + Pearson on categorical_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_numeric,
            "technique": "target_encoding_pearson",
            "target_variable": "annual_revenue",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_decision_trees_regressor(self, client, uploaded_categorical_numeric):
        """Test Decision Trees regressor on categorical_numeric dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_numeric,
            "technique": "decision_trees_regressor",
            "target_variable": "annual_revenue",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data


# ════════════════════════════════════════════════════════════════════════════════
# CATEGÓRICA → CATEGÓRICA (CLASSIFICATION WITH CATEGORICAL FEATURES)
# ════════════════════════════════════════════════════════════════════════════════

class TestCategoricalCategorical:
    """Tests for Categorical → Categorical techniques."""

    def test_decision_trees_classifier_cat(self, client, uploaded_categorical_categorical):
        """Test Decision Trees classifier on categorical_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_categorical,
            "technique": "decision_trees_classifier_cat",
            "target_variable": "product_type",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_relieff(self, client, uploaded_categorical_categorical):
        """Test ReliefF on categorical_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_categorical,
            "technique": "relieff",
            "target_variable": "product_type",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_mutual_info_classif_cat(self, client, uploaded_categorical_categorical):
        """Test Mutual Information classification on categorical_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_categorical,
            "technique": "mutual_info_classif_cat",
            "target_variable": "product_type",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data

    def test_random_forest_classifier_cat(self, client, uploaded_categorical_categorical):
        """Test Random Forest classifier on categorical_categorical dataset."""
        request_data = {
            "dataset_id": uploaded_categorical_categorical,
            "technique": "random_forest_classifier_cat",
            "target_variable": "product_type",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data


# ════════════════════════════════════════════════════════════════════════════════
# PARAMETRIZED TESTS: TEST ALL TECHNIQUES WITH CORRECT DATASETS
# ════════════════════════════════════════════════════════════════════════════════

class TestTechniquesParametrized:
    """Parametrized tests to ensure all 14 techniques work."""

    # Numerical → Numerical
    @pytest.mark.parametrize("technique", [
        "lasso",
        "rfe",
        "decision_trees_numeric",
    ])
    def test_numerical_to_numerical_techniques(self, client, uploaded_numeric_numeric, technique):
        """Test all Numerical→Numerical techniques."""
        request_data = {
            "dataset_id": uploaded_numeric_numeric,
            "technique": technique,
            "target_variable": "final_salary",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200

    # Numerical → Categorical
    @pytest.mark.parametrize("technique", [
        "decision_trees_classifier",
        "random_forest_classifier",
        "xgboost_classifier",
        "mutual_info_classif",
    ])
    def test_numerical_to_categorical_techniques(self, client, uploaded_numeric_categorical, technique):
        """Test all Numerical→Categorical techniques."""
        request_data = {
            "dataset_id": uploaded_numeric_categorical,
            "technique": technique,
            "target_variable": "final_grade",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200

    # Categorical → Numerical
    @pytest.mark.parametrize("technique", [
        "catboost",
        "target_encoding_pearson",
        "decision_trees_regressor",
    ])
    def test_categorical_to_numerical_techniques(self, client, uploaded_categorical_numeric, technique):
        """Test all Categorical→Numerical techniques."""
        request_data = {
            "dataset_id": uploaded_categorical_numeric,
            "technique": technique,
            "target_variable": "annual_revenue",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200

    # Categorical → Categorical
    @pytest.mark.parametrize("technique", [
        "decision_trees_classifier_cat",
        "relieff",
        "mutual_info_classif_cat",
        "random_forest_classifier_cat",
    ])
    def test_categorical_to_categorical_techniques(self, client, uploaded_categorical_categorical, technique):
        """Test all Categorical→Categorical techniques."""
        request_data = {
            "dataset_id": uploaded_categorical_categorical,
            "technique": technique,
            "target_variable": "product_type",
            "n_features_to_select": 2
        }

        response = client.post("/api/v1/analysis/execute", json=request_data)
        assert response.status_code == 200


# ════════════════════════════════════════════════════════════════════════════════
# ENDPOINT TESTS WITH IDEAL DATASETS
# ════════════════════════════════════════════════════════════════════════════════

class TestEndpointsWithIdealDatasets:
    """Test all endpoints with ideal datasets."""

    def test_upload_numeric_numeric(self, client, numeric_numeric_csv):
        """Test uploading numeric_numeric dataset."""
        csv_file = ("numeric_numeric.csv", BytesIO(numeric_numeric_csv.encode()), "text/csv")
        response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["shape"] == [16, 5]

    def test_statistics_numeric_numeric(self, client, uploaded_numeric_numeric):
        """Test statistics endpoint with numeric_numeric dataset."""
        response = client.get(f"/api/v1/datasets/{uploaded_numeric_numeric}/statistics")

        assert response.status_code == 200
        data = response.json()
        assert data["total_rows"] == 16
        assert data["total_columns"] == 5
        assert len(data["numerical_columns"]) == 5

    def test_quality_report_numeric_numeric(self, client, uploaded_numeric_numeric):
        """Test quality report endpoint with numeric_numeric dataset."""
        response = client.get(f"/api/v1/datasets/{uploaded_numeric_numeric}/quality-report")

        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "preprocessing_suggestions" in data

    def test_recommend_techniques_numeric_numeric(self, client, uploaded_numeric_numeric):
        """Test technique recommendation for numeric_numeric dataset."""
        response = client.post(
            "/api/v1/techniques/recommend",
            params={"dataset_id": uploaded_numeric_numeric, "target_variable": "final_salary"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "recommended_techniques" in data
        assert len(data["recommended_techniques"]) > 0
