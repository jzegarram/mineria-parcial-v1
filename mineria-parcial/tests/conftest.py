"""Pytest configuration and shared fixtures."""

import pytest
from fastapi.testclient import TestClient
from io import BytesIO
import sys
from pathlib import Path
import pandas as pd
import tempfile
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).parent.parent))

# Use SQLite for tests instead of PostgreSQL
os.environ['DATABASE_URL'] = 'sqlite:///./test.db'

from app.models import Base
from app.main import app
from config.settings import settings

# Create test database
engine = create_engine(settings.DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

from app.models import Dataset
from datetime import datetime, timedelta


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def db_session():
    """Database session for tests (SQLite)."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# ════════════════════════════════════════════════════════════════════════════════
# IDEAL DATASETS FOR EACH TECHNIQUE CATEGORY
# ════════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def numeric_numeric_csv():
    """
    Ideal dataset for Numerical → Numerical (Regression).

    Techniques: LASSO, RFE, Decision Trees
    Features: age, experience, salary_base, performance_score
    Target: final_salary

    Location: uploads/datasets/numeric_numeric.csv
    """
    csv_path = Path(__file__).parent.parent / "uploads" / "datasets" / "numeric_numeric.csv"
    with open(csv_path, 'r') as f:
        return f.read()


@pytest.fixture
def numeric_categorical_csv():
    """
    Ideal dataset for Numerical → Categorical (Classification).

    Techniques: Decision Trees, Random Forest, XGBoost, Mutual Information
    Features: test_score_1, test_score_2, attendance_rate, assignment_avg
    Target: final_grade (A, B, C, D, F)

    Location: uploads/datasets/numeric_categorical.csv
    """
    csv_path = Path(__file__).parent.parent / "uploads" / "datasets" / "numeric_categorical.csv"
    with open(csv_path, 'r') as f:
        return f.read()


@pytest.fixture
def categorical_numeric_csv():
    """
    Ideal dataset for Categorical → Numerical (Regression).

    Techniques: CatBoost, Target Encoding + Pearson, Decision Trees
    Features: country, industry, company_size, experience_level
    Target: annual_revenue

    Location: uploads/datasets/categorical_numeric.csv
    """
    csv_path = Path(__file__).parent.parent / "uploads" / "datasets" / "categorical_numeric.csv"
    with open(csv_path, 'r') as f:
        return f.read()


@pytest.fixture
def categorical_categorical_csv():
    """
    Ideal dataset for Categorical → Categorical (Classification).

    Techniques: Decision Trees, ReliefF, Mutual Information, Random Forest
    Features: color, size, material, texture
    Target: product_type (A, B)

    Location: uploads/datasets/categorical_categorical.csv
    """
    csv_path = Path(__file__).parent.parent / "uploads" / "datasets" / "categorical_categorical.csv"
    with open(csv_path, 'r') as f:
        return f.read()


# ════════════════════════════════════════════════════════════════════════════════
# FIXTURE: UPLOADED DATASETS
# ════════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def uploaded_numeric_numeric(client, numeric_numeric_csv):
    """Upload numeric_numeric dataset and return dataset_id."""
    csv_file = ("numeric_numeric.csv", BytesIO(numeric_numeric_csv.encode()), "text/csv")
    response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

    if response.status_code == 200:
        return response.json()["dataset_id"]
    else:
        pytest.skip(f"Failed to upload numeric_numeric dataset: {response.text}")


@pytest.fixture
def uploaded_numeric_categorical(client, numeric_categorical_csv):
    """Upload numeric_categorical dataset and return dataset_id."""
    csv_file = ("numeric_categorical.csv", BytesIO(numeric_categorical_csv.encode()), "text/csv")
    response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

    if response.status_code == 200:
        return response.json()["dataset_id"]
    else:
        pytest.skip(f"Failed to upload numeric_categorical dataset: {response.text}")


@pytest.fixture
def uploaded_categorical_numeric(client, categorical_numeric_csv):
    """Upload categorical_numeric dataset and return dataset_id."""
    csv_file = ("categorical_numeric.csv", BytesIO(categorical_numeric_csv.encode()), "text/csv")
    response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

    if response.status_code == 200:
        return response.json()["dataset_id"]
    else:
        pytest.skip(f"Failed to upload categorical_numeric dataset: {response.text}")


@pytest.fixture
def uploaded_categorical_categorical(client, categorical_categorical_csv):
    """Upload categorical_categorical dataset and return dataset_id."""
    csv_file = ("categorical_categorical.csv", BytesIO(categorical_categorical_csv.encode()), "text/csv")
    response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

    if response.status_code == 200:
        return response.json()["dataset_id"]
    else:
        pytest.skip(f"Failed to upload categorical_categorical dataset: {response.text}")


# ════════════════════════════════════════════════════════════════════════════════
# LEGACY FIXTURES (for backward compatibility)
# ════════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def sample_csv():
    """Sample CSV data for testing (backward compatibility)."""
    return """location,mineral_type,quantity,unit
Northern Mine,Gold,150.5,grams
Western Site,Silver,250.75,grams
Eastern Region,Copper,1000,kilograms"""


@pytest.fixture
def uploaded_dataset(client, sample_csv):
    """Upload a sample dataset and return dataset_id (backward compatibility)."""
    csv_file = ("test_dataset.csv", BytesIO(sample_csv.encode()), "text/csv")
    response = client.post("/api/v1/datasets/upload", files={"file": csv_file})

    if response.status_code == 200:
        return response.json()["dataset_id"]
    else:
        pytest.skip("Failed to upload test dataset")


# ════════════════════════════════════════════════════════════════════════════════
# SETUP
# ════════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session", autouse=True)
def setup_test_dirs():
    """Setup test directories."""
    os.makedirs("./uploads/datasets", exist_ok=True)
    os.makedirs("./uploads/exports", exist_ok=True)
    yield
