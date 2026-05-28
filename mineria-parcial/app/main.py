"""FastAPI application for advanced feature selection in mining data."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
from app.models import Base
from app.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Feature Selection Mining API",
    description="""
    # 🚀 Advanced Feature Selection for Mining Data

    Professional API for applying 14 advanced feature selection techniques.

    ## Features
    - 📤 Upload and validate CSV datasets
    - 📊 Explore data with comprehensive statistics
    - 🤖 Apply 14 advanced ML techniques
    - 📈 Get feature importance rankings
    - 💾 Export processed datasets

    ## 14 Advanced Techniques
    - **Numérica→Numérica** (3): LASSO, RFE, Decision Trees
    - **Numérica→Categórica** (4): Decision Trees, Random Forest, XGBoost, Mutual Information
    - **Categórica→Numérica** (3): CatBoost, Target Encoding + Pearson, Decision Trees
    - **Categórica→Categórica** (4): Decision Trees, ReliefF, Mutual Information, Random Forest
    """,
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    contact={
        "name": "Mining Analytics Team",
        "url": "https://github.com/yourusername",
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ════════════════════════════════════════════════════════════════════════════════
# HEALTH & INFO ENDPOINTS
# ════════════════════════════════════════════════════════════════════════════════

@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("=" * 80)
    logger.info("🚀 Feature Selection Mining API v2.0.0 Starting")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'SQLite'}")
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")
    logger.info("=" * 80)


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("=" * 80)
    logger.info("🛑 Feature Selection Mining API Shutting Down")
    logger.info("=" * 80)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    logger.debug("Health check requested")
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.debug("Health check passed")
        return {
            "status": "healthy",
            "database": "connected",
            "api": "running",
            "version": "2.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}, 503


@app.get("/")
def read_root():
    """API information and available endpoints."""
    return {
        "name": "Feature Selection Mining API",
        "version": "2.0.0",
        "status": "production",
        "docs": "/api/docs",
        "health": "/health",
        "techniques": 14,
        "main_endpoints": {
            "techniques": "/api/v1/techniques",
            "upload": "/api/v1/datasets/upload",
            "statistics": "/api/v1/datasets/{dataset_id}/statistics",
            "quality_report": "/api/v1/datasets/{dataset_id}/quality-report",
            "execute": "/api/v1/analysis/execute",
            "results": "/api/v1/analysis/jobs/{job_id}/results",
            "export": "/api/v1/datasets/export"
        }
    }


# ════════════════════════════════════════════════════════════════════════════════
# INCLUDE ROUTERS
# ════════════════════════════════════════════════════════════════════════════════

from app.feature_api import router as feature_router
from app.feature_api_normalized import router as feature_normalized_router
from app.feature_export import router as feature_export_router
from app.feature_api_techniques import router as feature_techniques_router

app.include_router(feature_router)
app.include_router(feature_normalized_router)
app.include_router(feature_export_router)
app.include_router(feature_techniques_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
