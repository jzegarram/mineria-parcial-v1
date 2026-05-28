"""
Centralized constants for the Feature Selection API.

Single source of truth for all magic numbers, strings, and paths.
"""

# ════════════════════════════════════════════════════════════════════════════════
# FILE PATHS
# ════════════════════════════════════════════════════════════════════════════════

UPLOAD_BASE_DIR = "./uploads"
DATASETS_DIR = f"{UPLOAD_BASE_DIR}/datasets"
EXPORTS_DIR = f"{UPLOAD_BASE_DIR}/exports"

# ════════════════════════════════════════════════════════════════════════════════
# JOB STATUS VALUES
# ════════════════════════════════════════════════════════════════════════════════

JOB_STATUS_PENDING = "pending"
JOB_STATUS_PROCESSING = "processing"
JOB_STATUS_COMPLETED = "completed"
JOB_STATUS_FAILED = "failed"

JOB_STATUSES = {
    JOB_STATUS_PENDING: 0,
    JOB_STATUS_PROCESSING: 50,
    JOB_STATUS_COMPLETED: 100,
    JOB_STATUS_FAILED: -1,
}

# ════════════════════════════════════════════════════════════════════════════════
# MACHINE LEARNING HYPERPARAMETERS
# ════════════════════════════════════════════════════════════════════════════════

# Random state for reproducibility
RANDOM_STATE = 42

# Ensemble parameters
N_ESTIMATORS_DEFAULT = 100
N_ESTIMATORS_EVAL = 50

# Tree parameters
MAX_DEPTH_DEFAULT = 10
MIN_SAMPLES_SPLIT_DEFAULT = 5

# Cross-validation
CV_FOLDS_DEFAULT = 5

# Feature selection
N_FEATURES_DEFAULT = 10

# Test/train split
TEST_SIZE_DEFAULT = 0.2

# LASSO/RFE specific
LASSO_ALPHA_DEFAULT = 0.01

# Correlation thresholds
CORRELATION_THRESHOLD_HIGH = 0.95
CORRELATION_THRESHOLD_STRONG = 0.7

# ════════════════════════════════════════════════════════════════════════════════
# UUID PREFIXES
# ════════════════════════════════════════════════════════════════════════════════

UUID_PREFIX_DATASET = "ds"
UUID_PREFIX_JOB = "job"
UUID_PREFIX_EXPORT = "export"

UUID_LENGTH = 12

# ════════════════════════════════════════════════════════════════════════════════
# API RESPONSES
# ════════════════════════════════════════════════════════════════════════════════

RESPONSE_STATUS_SUCCESS = "success"
RESPONSE_STATUS_QUEUED = "queued"
RESPONSE_STATUS_ERROR = "error"

# ════════════════════════════════════════════════════════════════════════════════
# VALIDATION CONSTRAINTS
# ════════════════════════════════════════════════════════════════════════════════

MIN_DATASET_ROWS = 10
MAX_DATASET_SIZE_MB = 500
MAX_FEATURES_TO_SELECT = 100

MISSING_VALUES_THRESHOLD_STRICT = 0.5
MISSING_VALUES_THRESHOLD_PERMISSIVE = 0.8

DUPLICATE_ROWS_THRESHOLD_STRICT = 0.05
OUTLIER_THRESHOLD_STRICT = 0.1

HIGH_CARDINALITY_RATIO = 0.1

# ════════════════════════════════════════════════════════════════════════════════
# EXPORT FORMATS
# ════════════════════════════════════════════════════════════════════════════════

EXPORT_FORMAT_CSV = "csv"
EXPORT_FORMAT_PARQUET = "parquet"

EXPORT_FORMATS = [EXPORT_FORMAT_CSV, EXPORT_FORMAT_PARQUET]

# ════════════════════════════════════════════════════════════════════════════════
# MIME TYPES
# ════════════════════════════════════════════════════════════════════════════════

MIME_TYPE_CSV = "text/csv"
MIME_TYPE_PARQUET = "application/octet-stream"
MIME_TYPE_JSON = "application/json"

# ════════════════════════════════════════════════════════════════════════════════
# COMPLEXITY LEVELS
# ════════════════════════════════════════════════════════════════════════════════

COMPLEXITY_LOW = "low"
COMPLEXITY_MEDIUM = "medium"
COMPLEXITY_HIGH = "high"

# ════════════════════════════════════════════════════════════════════════════════
# MESSAGE TEMPLATES
# ════════════════════════════════════════════════════════════════════════════════

MESSAGE_UPLOAD_SUCCESS = "Dataset uploaded and validated. {issue_count} quality notes."
MESSAGE_JOB_QUEUED = "Analysis started. Check status with /analysis/jobs/{job_id}"
MESSAGE_JOB_STATUS = "Job is {status}"
MESSAGE_TECHNIQUE_NOT_FOUND = "Technique '{technique_id}' not found"
MESSAGE_DATASET_NOT_FOUND = "Dataset not found"
MESSAGE_JOB_NOT_FOUND = "Job not found"
MESSAGE_TARGET_NOT_IN_DATASET = "Target variable '{target}' not in dataset"
MESSAGE_INVALID_FORMAT = "Invalid format: {format}. Use: {valid_formats}"

# ════════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTION
# ════════════════════════════════════════════════════════════════════════════════

def get_file_path(directory: str, file_id: str, extension: str = "") -> str:
    """Generate file path with consistent format."""
    ext = extension if extension.startswith(".") else f".{extension}" if extension else ""
    return f"{directory}/{file_id}{ext}"
