"""
Feature Selection API Endpoints.

Architecture:
- Layer 1: Request/Response handling (FastAPI routes)
- Layer 2: Business logic (validation, orchestration)
- Layer 3: Data persistence (database)
- Layer 4: ML execution (feature selection)
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import os
import uuid
import logging
from typing import Dict, List, Optional

from app.models import Base, Dataset, AnalysisJob
from app.main import engine, SessionLocal
from app.schema import (
    UploadResponse, DatasetPreview, DatasetStatistics,
    AnalysisRequest, AnalysisResult, JobStatus, ExportRequest, ExportResponse,
    DatasetListResponse, DatasetListItem, AnalysisJobListResponse, AnalysisJobListItem,
)
from app.feature_selection import FeatureSelectionEngine
from app.csv_handler import CSVHandler
from app.validators import DataValidator, ValidationLevel
from app.technique_metadata import (
    get_technique_metadata, get_all_techniques_metadata, get_techniques_by_types
)
from app.constants import (
    DATASETS_DIR, EXPORTS_DIR, UUID_PREFIX_DATASET, UUID_PREFIX_JOB, UUID_PREFIX_EXPORT,
    UUID_LENGTH, JOB_STATUS_PENDING, JOB_STATUS_PROCESSING, JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED, JOB_STATUSES, EXPORT_FORMAT_CSV, EXPORT_FORMAT_PARQUET,
    EXPORT_FORMATS, MESSAGE_JOB_QUEUED, MESSAGE_TECHNIQUE_NOT_FOUND,
    MESSAGE_DATASET_NOT_FOUND, MESSAGE_JOB_NOT_FOUND, MESSAGE_TARGET_NOT_IN_DATASET,
    MESSAGE_INVALID_FORMAT, get_file_path
)
from config.settings import settings

# ════════════════════════════════════════════════════════════════════════════════
# LOGGING SETUP
# ════════════════════════════════════════════════════════════════════════════════

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

# ════════════════════════════════════════════════════════════════════════════════
# DATABASE & SETUP
# ════════════════════════════════════════════════════════════════════════════════

Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/api/v1", tags=["Feature Selection"])


# ════════════════════════════════════════════════════════════════════════════════
# 🔧 DEPENDENCIES
# ════════════════════════════════════════════════════════════════════════════════

def get_db():
    """Database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_upload_dirs():
    """Ensure upload directories exist."""
    os.makedirs(DATASETS_DIR, exist_ok=True)
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    logger.info(f"Upload directories verified: {DATASETS_DIR}, {EXPORTS_DIR}")


ensure_upload_dirs()


# ════════════════════════════════════════════════════════════════════════════════
# 1️⃣ TECHNIQUES METADATA (FOR FRONTEND)
# ════════════════════════════════════════════════════════════════════════════════

@router.get("/techniques")
async def list_techniques():
    """Get all 14 advanced feature selection techniques with complete metadata."""
    logger.info("Fetching all techniques metadata")

    all_techniques = get_all_techniques_metadata()

    grouped = {
        "numerical->numerical": {},
        "numerical->categorical": {},
        "categorical->numerical": {},
        "categorical->categorical": {},
    }

    for tech_id, meta in all_techniques.items():
        key = f"{meta.suitable_for_input}->{meta.suitable_for_output}"
        grouped[key][tech_id] = meta.dict()

    logger.info(f"Returned {len(all_techniques)} techniques")

    return {
        "techniques": {k: v.dict() for k, v in all_techniques.items()},
        "total": len(all_techniques),
        "grouped_by_input_output": grouped,
        "message": "All 14 advanced techniques ready"
    }


@router.get("/techniques/{technique_id}")
async def get_technique_details(technique_id: str):
    """Get complete metadata for a specific technique."""
    logger.info(f"Fetching details for technique: {technique_id}")

    try:
        meta = get_technique_metadata(technique_id)
        return {**meta.dict(), "metadata_type": "complete_technique_specification"}
    except ValueError as e:
        logger.warning(f"Technique not found: {technique_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_TECHNIQUE_NOT_FOUND.format(technique_id=technique_id))


@router.post("/techniques/recommend")
async def recommend_techniques(dataset_id: str, target_variable: str, db: Session = Depends(get_db)):
    """Recommend suitable techniques based on dataset characteristics."""
    logger.info(f"Recommending techniques for dataset {dataset_id}, target: {target_variable}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)
    if target_variable not in df.columns:
        logger.error(f"Target variable not in dataset: {target_variable}")
        raise HTTPException(status_code=400, detail=MESSAGE_TARGET_NOT_IN_DATASET.format(target=target_variable))

    numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

    input_type = (
        "numerical" if target_variable in numerical_cols else
        "categorical" if target_variable in categorical_cols else
        "mixed"
    )
    output_type = "numerical" if target_variable in numerical_cols else "categorical"

    if input_type == "mixed":
        recommended = {
            **get_techniques_by_types("numerical", output_type),
            **get_techniques_by_types("categorical", output_type)
        }
    else:
        recommended = get_techniques_by_types(input_type, output_type)

    logger.info(f"Recommended {len(recommended)} techniques for {input_type}->{output_type}")

    return {
        "dataset_id": dataset_id,
        "input_type": input_type,
        "output_type": output_type,
        "recommended_techniques": {k: v.dict() for k, v in recommended.items()},
        "count": len(recommended),
    }


# ════════════════════════════════════════════════════════════════════════════════
# 2️⃣ DATASET MANAGEMENT
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/datasets/upload", response_model=UploadResponse)
async def upload_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and validate CSV dataset."""
    logger.info(f"Uploading dataset: {file.filename}")

    try:
        content = await file.read()
        df = CSVHandler.read_csv_bytes(content)

        is_valid, validation_issues = DataValidator.validate_dataset(
            df, target_variable=None, level=ValidationLevel.MODERATE
        )

        if not is_valid:
            logger.warning(f"Validation failed: {validation_issues}")
            raise HTTPException(status_code=400, detail="; ".join(validation_issues))

        dataset_id = f"{UUID_PREFIX_DATASET}_{uuid.uuid4().hex[:UUID_LENGTH]}"
        file_path = get_file_path(DATASETS_DIR, dataset_id, "csv")

        df.to_csv(file_path, index=False)

        columns_metadata = []
        for col in df.columns:
            columns_metadata.append({
                "name": col,
                "dtype": str(df[col].dtype),
                "null_count": int(df[col].isnull().sum()),
                "unique_values": int(df[col].nunique()),
                "null_percentage": float(df[col].isnull().sum() / len(df) * 100)
            })

        dataset = Dataset(
            id=dataset_id,
            filename=f"{dataset_id}.csv",
            original_filename=file.filename,
            file_path=file_path,
            shape_rows=df.shape[0],
            shape_cols=df.shape[1],
            memory_usage_mb=df.memory_usage(deep=True).sum() / 1024 / 1024,
            columns_metadata=columns_metadata,
            expires_at=datetime.utcnow() + timedelta(days=settings.DATASET_EXPIRATION_DAYS)
        )
        db.add(dataset)
        db.commit()

        logger.info(f"Dataset uploaded successfully: {dataset_id}")

        return UploadResponse(
            dataset_id=dataset_id,
            filename=file.filename,
            status="success",
            message=f"Dataset validated. {len(validation_issues)} notes.",
            shape=df.shape,
            estimated_processing_time_seconds=10
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")


@router.get("/datasets", response_model=DatasetListResponse)
async def list_datasets(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List all uploaded datasets with pagination."""
    logger.info(f"Listing datasets: limit={limit}, offset={offset}")

    query = db.query(Dataset)
    total_count = query.count()
    datasets = query.order_by(Dataset.uploaded_at.desc()).offset(offset).limit(limit).all()

    items = [
        DatasetListItem(
            dataset_id=ds.id,
            filename=ds.filename,
            original_filename=ds.original_filename,
            shape=[ds.shape_rows, ds.shape_cols],
            total_rows=ds.shape_rows,
            total_columns=ds.shape_cols,
            uploaded_at=ds.uploaded_at,
            memory_usage_mb=ds.memory_usage_mb,
            status="ready"
        )
        for ds in datasets
    ]

    logger.info(f"Returned {len(items)} datasets out of {total_count} total")

    return DatasetListResponse(
        datasets=items,
        count=total_count,
        limit=limit,
        offset=offset
    )


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """Delete a dataset and associated analysis jobs."""
    logger.info(f"Deleting dataset: {dataset_id}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    # Delete associated jobs
    jobs = db.query(AnalysisJob).filter(AnalysisJob.dataset_id == dataset_id).all()
    for job in jobs:
        db.delete(job)

    # Delete dataset file
    if os.path.exists(dataset.file_path):
        os.remove(dataset.file_path)
        logger.info(f"Deleted dataset file: {dataset.file_path}")

    db.delete(dataset)
    db.commit()

    logger.info(f"Dataset deleted: {dataset_id}")

    return {
        "message": "Dataset deleted successfully",
        "dataset_id": dataset_id,
        "jobs_deleted": len(jobs)
    }


@router.get("/datasets/{dataset_id}/preview", response_model=DatasetPreview)
async def get_dataset_preview(dataset_id: str, db: Session = Depends(get_db)):
    """Get dataset preview and metadata."""
    logger.info(f"Fetching preview for dataset: {dataset_id}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    return DatasetPreview(
        dataset_id=dataset.id,
        filename=dataset.original_filename,
        shape=(dataset.shape_rows, dataset.shape_cols),
        columns=[],
        memory_usage_mb=dataset.memory_usage_mb,
        uploaded_at=dataset.uploaded_at
    )


@router.get("/datasets/{dataset_id}/statistics", response_model=DatasetStatistics)
async def get_dataset_statistics(dataset_id: str, db: Session = Depends(get_db)):
    """Get comprehensive statistical summary of dataset."""
    logger.info(f"Fetching statistics for dataset: {dataset_id}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)
    numerical = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical = df.select_dtypes(include=['object']).columns.tolist()

    column_stats = {}
    for col in df.columns:
        if df[col].dtype in [np.int64, np.float64]:
            column_stats[col] = {
                "mean": float(df[col].mean()),
                "std": float(df[col].std()),
                "min": float(df[col].min()),
                "max": float(df[col].max()),
            }
        else:
            column_stats[col] = {
                "unique": int(df[col].nunique()),
                "most_common": str(df[col].value_counts().index[0])
            }

    return DatasetStatistics(
        dataset_id=dataset_id,
        total_rows=dataset.shape_rows,
        total_columns=dataset.shape_cols,
        numerical_columns=numerical,
        categorical_columns=categorical,
        missing_values={col: int(df[col].isnull().sum()) for col in df.columns},
        column_stats=column_stats
    )


@router.get("/datasets/{dataset_id}/quality-report")
async def get_dataset_quality(dataset_id: str, db: Session = Depends(get_db)):
    """Get data quality analysis and preprocessing suggestions."""
    logger.info(f"Generating quality report for dataset: {dataset_id}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)
    summary = DataValidator.get_data_summary(df)
    suggestions = DataValidator.suggest_preprocessing(df, target_variable=None)

    return {
        "dataset_id": dataset_id,
        "summary": summary,
        "preprocessing_suggestions": suggestions
    }


@router.get("/datasets/{dataset_id}/download")
async def download_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """Download original CSV dataset for analysis."""
    logger.info(f"Downloading dataset: {dataset_id}")

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    if not os.path.exists(dataset.file_path):
        logger.error(f"File not found on disk: {dataset.file_path}")
        raise HTTPException(status_code=404, detail="File not found")

    logger.info(f"Dataset downloaded: {dataset_id}")
    return FileResponse(
        dataset.file_path,
        filename=dataset.original_filename,
        media_type="text/csv"
    )


# ════════════════════════════════════════════════════════════════════════════════
# 3️⃣ FEATURE SELECTION ANALYSIS
# ════════════════════════════════════════════════════════════════════════════════

def execute_analysis_background(
    job_id: str,
    dataset_id: str,
    technique: str,
    target_variable: str,
    n_features: int,
):
    """Background task to execute feature selection."""
    logger.info(f"Starting analysis job {job_id}: technique={technique}, target={target_variable}")

    db = SessionLocal()
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    job.status = JOB_STATUS_PROCESSING
    db.commit()

    try:
        dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
        df = pd.read_csv(dataset.file_path)

        if target_variable not in df.columns:
            raise ValueError(f"Target '{target_variable}' not found")

        is_valid, issues = DataValidator.validate_dataset(
            df, target_variable, level=ValidationLevel.MODERATE
        )
        if not is_valid:
            raise ValueError("; ".join(issues))

        task_type = "regression" if df[target_variable].dtype in [np.int64, np.float64] else "classification"

        engine = FeatureSelectionEngine(df, target_variable, task_type)
        results = engine.execute_analysis(technique, k=n_features)

        job.status = JOB_STATUS_COMPLETED
        job.selected_features = results['selected_features']
        job.feature_importances = {k: float(v) for k, v in results['feature_importances'].items()}
        job.metrics = results['metrics']
        job.execution_time_seconds = 5.0
        job.completed_at = datetime.utcnow()
        db.commit()

        logger.info(f"Job {job_id} completed: {len(results['selected_features'])} features selected")

    except Exception as e:
        job.status = JOB_STATUS_FAILED
        job.error_message = str(e)
        db.commit()
        logger.error(f"Job {job_id} failed: {str(e)}")
    finally:
        db.close()


@router.post("/analysis/execute")
async def execute_analysis(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Execute feature selection analysis in background."""
    logger.info(f"Executing analysis: dataset={request.dataset_id}, technique={request.technique}")

    try:
        get_technique_metadata(request.technique)
    except ValueError:
        logger.error(f"Invalid technique: {request.technique}")
        raise HTTPException(status_code=400, detail=MESSAGE_TECHNIQUE_NOT_FOUND.format(technique_id=request.technique))

    dataset = db.query(Dataset).filter(Dataset.id == request.dataset_id).first()
    if not dataset:
        logger.error(f"Dataset not found: {request.dataset_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_DATASET_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)
    if request.target_variable not in df.columns:
        logger.error(f"Target variable not found: {request.target_variable}")
        raise HTTPException(status_code=400, detail=MESSAGE_TARGET_NOT_IN_DATASET.format(target=request.target_variable))

    job_id = f"{UUID_PREFIX_JOB}_{uuid.uuid4().hex[:UUID_LENGTH]}"
    job = AnalysisJob(
        id=job_id,
        dataset_id=request.dataset_id,
        technique=request.technique,
        target_variable=request.target_variable,
        status=JOB_STATUS_PENDING
    )
    db.add(job)
    db.commit()

    background_tasks.add_task(
        execute_analysis_background,
        job_id, request.dataset_id, request.technique,
        request.target_variable, request.n_features_to_select
    )

    logger.info(f"Analysis job queued: {job_id}")

    return {
        "job_id": job_id,
        "status": "queued",
        "message": MESSAGE_JOB_QUEUED.format(job_id=job_id),
        "estimated_time_seconds": 30
    }


@router.get("/analysis/jobs", response_model=AnalysisJobListResponse)
async def list_analysis_jobs(
    dataset_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List analysis jobs with optional filters."""
    logger.info(f"Listing analysis jobs: dataset_id={dataset_id}, status={status}, limit={limit}, offset={offset}")

    query = db.query(AnalysisJob)

    if dataset_id:
        query = query.filter(AnalysisJob.dataset_id == dataset_id)

    if status:
        query = query.filter(AnalysisJob.status == status)

    total = query.count()
    jobs = query.order_by(AnalysisJob.created_at.desc()).offset(offset).limit(limit).all()

    items = []
    for job in jobs:
        dataset = db.query(Dataset).filter(Dataset.id == job.dataset_id).first()
        items.append(
            AnalysisJobListItem(
                job_id=job.id,
                dataset_id=job.dataset_id,
                filename=dataset.original_filename if dataset else "unknown",
                technique=job.technique,
                target_variable=job.target_variable,
                status=job.status,
                created_at=job.created_at,
                completed_at=job.completed_at,
                execution_time_seconds=job.execution_time_seconds,
                selected_features=job.selected_features,
                error_message=job.error_message
            )
        )

    logger.info(f"Returned {len(items)} jobs out of {total} total")

    return AnalysisJobListResponse(
        jobs=items,
        count=total,
        limit=limit,
        offset=offset
    )


@router.delete("/analysis/jobs/{job_id}")
async def delete_analysis_job(job_id: str, db: Session = Depends(get_db)):
    """Delete an analysis job."""
    logger.info(f"Deleting analysis job: {job_id}")

    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        logger.error(f"Job not found: {job_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_JOB_NOT_FOUND)

    db.delete(job)
    db.commit()

    logger.info(f"Job deleted: {job_id}")

    return {
        "message": "Job deleted successfully",
        "job_id": job_id
    }


@router.get("/analysis/jobs/{job_id}")
async def get_job_status(job_id: str, db: Session = Depends(get_db)):
    """Get status of analysis job."""
    logger.info(f"Fetching status for job: {job_id}")

    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        logger.error(f"Job not found: {job_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_JOB_NOT_FOUND)

    progress = JOB_STATUSES.get(job.status, 0)

    return JobStatus(
        job_id=job.id,
        status=job.status,
        progress_percentage=progress,
        message=f"Job is {job.status}",
        created_at=job.created_at,
        updated_at=job.completed_at or datetime.utcnow(),
        completed_at=job.completed_at,
        error_message=job.error_message
    )


@router.get("/analysis/jobs/{job_id}/results", response_model=AnalysisResult)
async def get_analysis_results(job_id: str, db: Session = Depends(get_db)):
    """Get detailed results from completed analysis."""
    logger.info(f"Fetching results for job: {job_id}")

    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        logger.error(f"Job not found: {job_id}")
        raise HTTPException(status_code=404, detail=MESSAGE_JOB_NOT_FOUND)

    if job.status != JOB_STATUS_COMPLETED:
        logger.warning(f"Job not completed: {job_id}, status={job.status}")
        raise HTTPException(status_code=400, detail=f"Job status: {job.status}")

    feature_importances = [
        {
            "feature_name": feat,
            "importance_score": float(score),
            "rank": rank + 1
        }
        for rank, (feat, score) in enumerate(sorted(
            job.feature_importances.items(),
            key=lambda x: x[1],
            reverse=True
        ))
    ]

    return AnalysisResult(
        job_id=job.id,
        dataset_id=job.dataset_id,
        technique_used=job.technique,
        target_variable=job.target_variable,
        selected_features=job.selected_features,
        feature_importances=feature_importances,
        model_accuracy=job.metrics.get('accuracy', 0.0),
        model_precision=job.metrics.get('precision', 0.0),
        model_recall=job.metrics.get('recall', 0.0),
        model_f1=job.metrics.get('f1', 0.0),
        execution_time_seconds=job.execution_time_seconds,
        created_at=job.created_at
    )


# ════════════════════════════════════════════════════════════════════════════════
# 4️⃣ EXPORT & DOWNLOAD
# ════════════════════════════════════════════════════════════════════════════════

@router.post("/datasets/export", response_model=ExportResponse)
async def export_dataset(request: ExportRequest, db: Session = Depends(get_db)):
    """Export selected features as new dataset."""
    logger.info(f"Exporting dataset for job: {request.job_id}, format: {request.format}")

    job = db.query(AnalysisJob).filter(AnalysisJob.id == request.job_id).first()
    if not job or job.status != JOB_STATUS_COMPLETED:
        logger.error(f"Job not completed or not found: {request.job_id}")
        raise HTTPException(status_code=400, detail="Job not completed or not found")

    if request.format not in EXPORT_FORMATS:
        logger.error(f"Invalid export format: {request.format}")
        raise HTTPException(
            status_code=400,
            detail=MESSAGE_INVALID_FORMAT.format(
                format=request.format,
                valid_formats=", ".join(EXPORT_FORMATS)
            )
        )

    dataset = db.query(Dataset).filter(Dataset.id == job.dataset_id).first()
    df = pd.read_csv(dataset.file_path)

    columns_to_export = request.include_features.copy()
    if request.include_target and job.target_variable not in columns_to_export:
        columns_to_export.append(job.target_variable)

    df_export = df[columns_to_export]

    export_id = uuid.uuid4().hex[:UUID_LENGTH]

    if request.format == EXPORT_FORMAT_CSV:
        file_path = get_file_path(EXPORTS_DIR, export_id, EXPORT_FORMAT_CSV)
        df_export.to_csv(file_path, index=False)
        file_name = f"features_selected_{export_id}.csv"
    else:  # parquet
        file_path = get_file_path(EXPORTS_DIR, export_id, EXPORT_FORMAT_PARQUET)
        df_export.to_parquet(file_path, index=False)
        file_name = f"features_selected_{export_id}.parquet"

    file_size_mb = os.path.getsize(file_path) / 1024 / 1024

    logger.info(f"Dataset exported: {file_name}, size: {file_size_mb:.2f}MB")

    return ExportResponse(
        file_name=file_name,
        file_size_mb=file_size_mb,
        download_url=f"/api/v1/files/download/{export_id}",
        expires_in_hours=settings.EXPORT_EXPIRATION_HOURS,
        created_at=datetime.utcnow()
    )


@router.get("/files/download/{file_id}")
async def download_file(file_id: str):
    """Download exported file."""
    logger.info(f"Downloading file: {file_id}")

    for ext in [EXPORT_FORMAT_CSV, EXPORT_FORMAT_PARQUET]:
        file_path = get_file_path(EXPORTS_DIR, file_id, ext)
        if os.path.exists(file_path):
            logger.info(f"File found and downloaded: {file_id}")
            return FileResponse(file_path, media_type="application/octet-stream")

    logger.error(f"File not found: {file_id}")
    raise HTTPException(status_code=404, detail="File not found")
