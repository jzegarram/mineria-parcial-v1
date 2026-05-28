"""Unified database models for Feature Selection API."""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Dataset(Base):
    """Store dataset metadata and file references."""
    __tablename__ = "datasets"

    id = Column(String(50), primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    shape_rows = Column(Integer, nullable=False)
    shape_cols = Column(Integer, nullable=False)
    memory_usage_mb = Column(Float, nullable=False)
    columns_metadata = Column(JSON, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)


class AnalysisJob(Base):
    """Track feature selection analysis jobs."""
    __tablename__ = "analysis_jobs"

    id = Column(String(50), primary_key=True, index=True)
    dataset_id = Column(String(50), nullable=False)
    technique = Column(String(50), nullable=False)
    target_variable = Column(String(100), nullable=False)
    status = Column(String(20), default="pending")
    selected_features = Column(JSON)
    feature_importances = Column(JSON)
    metrics = Column(JSON)
    execution_time_seconds = Column(Float)
    error_message = Column(String(1000))
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
