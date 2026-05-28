# Feature Selection Mining API v2.0.0 - Specification for Frontend

## 📋 Base URL
```
http://localhost:8000/api/v1
```

## 🔐 Authentication
No authentication required (open API - add if needed)

---

## 📡 ENDPOINTS

### 1️⃣ TECHNIQUES METADATA
Get all 14 advanced feature selection techniques with documentation

#### GET /techniques
**Purpose:** List all available feature selection techniques with metadata

**Response:**
```json
{
  "techniques": {
    "lasso": {
      "id": "lasso",
      "name": "LASSO",
      "category": "Numerical → Numerical",
      "description": "L1 regularization for automatic feature elimination",
      "mathematical_model": "min(||y - Xβ||² / (2n) + α||β||₁)",
      "complexity": "medium",
      "conditions_of_use": "Linear relationships, automatic elimination",
      "pros": ["High interpretability", "Fast"],
      "cons": ["Assumes linearity"],
      "parameters": {...}
    },
    // ... 13 more techniques
  }
}
```

#### GET /techniques/{technique_id}
**Purpose:** Get detailed metadata for a specific technique

**Parameters:**
- `technique_id` (path): ID like "lasso", "random_forest_classifier", etc.

**Response:**
```json
{
  "id": "lasso",
  "name": "LASSO",
  "description": "...",
  "mathematical_model": "...",
  "complexity": "medium",
  "pros": [...],
  "cons": [...],
  "parameters": {...}
}
```

#### POST /techniques/recommend
**Purpose:** Get recommended techniques based on dataset characteristics

**Query Parameters:**
- `dataset_id` (required): ID of uploaded dataset
- `target_variable` (required): Name of target column

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "input_type": "numerical",
  "output_type": "categorical",
  "recommended_techniques": {
    "random_forest_classifier": {...},
    "xgboost_classifier": {...},
    "decision_trees_classifier": {...},
    "mutual_info_classif": {...}
  },
  "count": 4
}
```

---

### 2️⃣ DATASET MANAGEMENT

#### POST /datasets/upload
**Purpose:** Upload and validate CSV dataset

**Request:**
- Content-Type: `multipart/form-data`
- File: CSV file

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "filename": "data.csv",
  "status": "success",
  "message": "Dataset validated. 0 notes.",
  "shape": [1000, 15],
  "estimated_processing_time_seconds": 10
}
```

**Error (400):**
```json
{
  "detail": "ERROR: Target variable 'X' not found in dataset"
}
```

---

#### GET /datasets/{dataset_id}/preview
**Purpose:** Get dataset preview and metadata

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "filename": "data.csv",
  "shape": [1000, 15],
  "columns": [
    {
      "name": "age",
      "dtype": "int64",
      "variable_type": "numerical",
      "null_count": 0,
      "null_percentage": 0.0,
      "unique_values": 85
    },
    // ... more columns
  ],
  "memory_usage_mb": 2.5,
  "uploaded_at": "2026-05-27T14:00:00"
}
```

---

#### GET /datasets/{dataset_id}/statistics
**Purpose:** Get comprehensive statistical summary

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "total_rows": 1000,
  "total_columns": 15,
  "numerical_columns": ["age", "income", "score"],
  "categorical_columns": ["category", "type"],
  "missing_values": {
    "age": 0,
    "income": 5,
    "category": 2
  },
  "column_stats": {
    "age": {
      "mean": 42.5,
      "std": 15.2,
      "min": 18,
      "max": 85
    },
    "category": {
      "unique": 5,
      "most_common": "A"
    }
  }
}
```

---

#### GET /datasets/{dataset_id}/quality-report
**Purpose:** Get data quality analysis and preprocessing suggestions

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "summary": {
    "shape": [1000, 15],
    "numerical_features": ["age", "income"],
    "categorical_features": ["category"],
    "missing_count": {"age": 0, "income": 5},
    "duplicate_rows": 2,
    "memory_usage_mb": 2.5,
    "dtypes": {"age": "int64", "category": "object"}
  },
  "preprocessing_suggestions": {
    "handle_missing": [
      "Column 'income': 5 missing values (0.5%)"
    ],
    "handle_categorical": [
      "Column 'category': Encode or use CatBoost/ReliefF techniques"
    ],
    "handle_outliers": [
      "Column 'age': 3 outliers detected"
    ],
    "feature_engineering": []
  }
}
```

---

### 3️⃣ FEATURE SELECTION ANALYSIS

#### POST /analysis/execute
**Purpose:** Execute feature selection analysis (async, returns job_id)

**Request Body:**
```json
{
  "dataset_id": "ds_abc123",
  "technique": "random_forest_classifier",
  "target_variable": "final_grade",
  "n_features_to_select": 5,
  "test_size": 0.2,
  "random_state": 42,
  "parameters": null
}
```

**Valid Techniques:**
```
Numerical → Numerical:
  - "lasso"
  - "rfe"
  - "decision_trees_numeric"

Numerical → Categorical:
  - "decision_trees_classifier"
  - "random_forest_classifier"
  - "xgboost_classifier"
  - "mutual_info_classif"

Categorical → Numerical:
  - "catboost"
  - "target_encoding_pearson"
  - "decision_trees_regressor"

Categorical → Categorical:
  - "decision_trees_classifier_cat"
  - "relieff"
  - "mutual_info_classif_cat"
  - "random_forest_classifier_cat"
```

**Response:**
```json
{
  "job_id": "job_xyz789",
  "dataset_id": "ds_abc123",
  "technique": "random_forest_classifier",
  "status": "queued",
  "message": "Analysis queued for processing"
}
```

---

#### GET /analysis/jobs/{job_id}
**Purpose:** Get job status

**Response:**
```json
{
  "job_id": "job_xyz789",
  "dataset_id": "ds_abc123",
  "technique": "random_forest_classifier",
  "target_variable": "final_grade",
  "status": "completed",
  "created_at": "2026-05-27T14:00:00",
  "completed_at": "2026-05-27T14:01:30",
  "execution_time_seconds": 90
}
```

**Status Values:** `"queued"`, `"processing"`, `"completed"`, `"failed"`

---

#### GET /analysis/jobs/{job_id}/results
**Purpose:** Get feature selection results (only available when status='completed')

**Response:**
```json
{
  "job_id": "job_xyz789",
  "dataset_id": "ds_abc123",
  "technique_used": "random_forest_classifier",
  "target_variable": "final_grade",
  "selected_features": ["test_score_1", "attendance_rate", "assignment_avg"],
  "feature_importances": [
    {
      "feature_name": "test_score_1",
      "importance_score": 0.45,
      "rank": 1
    },
    {
      "feature_name": "attendance_rate",
      "importance_score": 0.35,
      "rank": 2
    },
    {
      "feature_name": "assignment_avg",
      "importance_score": 0.20,
      "rank": 3
    }
  ],
  "model_accuracy": 0.92,
  "model_precision": 0.89,
  "model_recall": 0.91,
  "model_f1": 0.90,
  "execution_time_seconds": 90,
  "created_at": "2026-05-27T14:00:00"
}
```

---

### 4️⃣ EXPORT & DOWNLOAD

#### POST /datasets/export
**Purpose:** Export selected features as new dataset

**Request Body:**
```json
{
  "job_id": "job_xyz789",
  "include_features": ["test_score_1", "attendance_rate"],
  "include_target": true,
  "format": "csv"
}
```

**Valid Formats:** `"csv"`, `"parquet"`, `"json"`

**Response:**
```json
{
  "file_name": "export_abc123.csv",
  "file_size_mb": 0.5,
  "download_url": "/api/v1/files/download/export_abc123",
  "expires_in_hours": 24,
  "created_at": "2026-05-27T14:02:00"
}
```

---

#### GET /files/download/{file_id}
**Purpose:** Download exported file

**Response:** File binary content (CSV, Parquet, or JSON)

---

### 5️⃣ HEALTH & INFO

#### GET /health
**Purpose:** Check API health

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "api": "running",
  "version": "2.0.0"
}
```

---

#### GET /
**Purpose:** Get API information

**Response:**
```json
{
  "name": "Feature Selection Mining API",
  "version": "2.0.0",
  "status": "production",
  "docs": "/api/docs",
  "health": "/health",
  "techniques": 14,
  "main_endpoints": {
    "techniques": "/api/v1/techniques",
    "upload": "/api/v1/datasets/upload",
    ...
  }
}
```

---

## 🔄 WORKFLOW EXAMPLE

### Frontend Flow for User

```javascript
// 1. Upload dataset
POST /api/v1/datasets/upload
→ Returns: dataset_id = "ds_xyz"

// 2. Get statistics (optional)
GET /api/v1/datasets/ds_xyz/statistics
→ Shows rows, columns, dtypes

// 3. Get quality report (optional)
GET /api/v1/datasets/ds_xyz/quality-report
→ Shows missing values, suggestions

// 4. Get recommended techniques
POST /api/v1/techniques/recommend?dataset_id=ds_xyz&target_variable=price
→ Returns: [random_forest, xgboost, ...]

// 5. Execute analysis
POST /api/v1/analysis/execute
{
  "dataset_id": "ds_xyz",
  "technique": "random_forest",
  "target_variable": "price",
  "n_features_to_select": 5
}
→ Returns: job_id = "job_abc"

// 6. Poll for results
GET /api/v1/analysis/jobs/job_abc
→ Returns status: "processing" → "completed"

GET /api/v1/analysis/jobs/job_abc/results
→ Returns: selected_features, importances, metrics

// 7. Export results (optional)
POST /api/v1/datasets/export
{
  "job_id": "job_abc",
  "include_features": ["feature_1", "feature_2"],
  "format": "csv"
}
→ Returns: download_url

// 8. Download
GET /api/v1/files/download/export_xyz
→ Binary file content
```

---

## 📊 Data Types

### Variable Types
```
"numerical"     // Numbers: int, float
"categorical"   // Text: object, string
"mixed"         // Both numerical and categorical
```

### Task Types
```
Regression:     Numerical target
Classification: Categorical target
```

### 14 Techniques Organized By Category

```
Numerical → Numerical (3):
  ✓ LASSO
  ✓ RFE
  ✓ Decision Trees

Numerical → Categorical (4):
  ✓ Decision Trees
  ✓ Random Forest
  ✓ XGBoost
  ✓ Mutual Information

Categorical → Numerical (3):
  ✓ CatBoost
  ✓ Target Encoding + Pearson
  ✓ Decision Trees

Categorical → Categorical (4):
  ✓ Decision Trees
  ✓ ReliefF
  ✓ Mutual Information
  ✓ Random Forest
```

---

## ⚠️ Error Responses

### 400 Bad Request
```json
{
  "detail": "ERROR: Target variable 'X' not found in dataset"
}
```

### 404 Not Found
```json
{
  "detail": "Dataset not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Upload error: ..."
}
```

---

## 🎯 Frontend Integration Tips

1. **Upload flow:**
   - Show file picker
   - POST file to `/datasets/upload`
   - Save returned `dataset_id`

2. **Analysis flow:**
   - Let user select technique or recommend automatically
   - POST to `/analysis/execute`
   - Poll `/analysis/jobs/{job_id}` every 2 seconds
   - When status="completed", fetch `/analysis/jobs/{job_id}/results`

3. **Visualization:**
   - Bar chart for feature importances
   - Table for selected features
   - Metrics display: accuracy, precision, recall, F1

4. **Export:**
   - Allow CSV, Parquet export
   - Show download link
   - Track file expiration (24 hours)

---

## 🔗 Live Documentation (When API Running)

- **Swagger UI (Interactive):** http://localhost:8000/api/docs
- **ReDoc (Reference):** http://localhost:8000/api/redoc
- **OpenAPI JSON:** http://localhost:8000/api/openapi.json

---

**Ready to build the frontend!** 🚀
