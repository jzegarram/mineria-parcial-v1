# API Documentation - Feature Selection Mining v2.0.0

**Base URL:** `http://localhost:8000/api/v1`

---

## 📋 Tabla de Contenidos

1. [Salud & Info](#salud--info)
2. [Técnicas](#técnicas)
3. [Datasets](#datasets)
4. [Análisis](#análisis)
5. [Exportación](#exportación)
6. [Códigos de Estado](#códigos-de-estado)

---

## Salud & Info

### GET /health

Verifica el estado de la API y la conexión con la base de datos.

**Método:** GET  
**Autenticación:** No requerida

**Response (200 OK)**
```json
{
  "status": "healthy",
  "database": "connected",
  "api": "running",
  "version": "2.0.0"
}
```

**Response (503 Service Unavailable)**
```json
{
  "status": "unhealthy",
  "database": "disconnected",
  "error": "Connection refused"
}
```

---

### GET /

Información general de la API y endpoints disponibles.

**Método:** GET  
**Autenticación:** No requerida

**Response (200 OK)**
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
    "statistics": "/api/v1/datasets/{dataset_id}/statistics",
    "quality_report": "/api/v1/datasets/{dataset_id}/quality-report",
    "execute": "/api/v1/analysis/execute",
    "results": "/api/v1/analysis/jobs/{job_id}/results",
    "export": "/api/v1/datasets/export"
  }
}
```

---

## Técnicas

### GET /techniques

Lista todas las 14 técnicas de selección de características disponibles.

**Método:** GET  
**Autenticación:** No requerida

**Response (200 OK)**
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
      "suitable_for_input": "numerical",
      "suitable_for_output": "numerical",
      "conditions_of_use": "Linear relationships, automatic elimination",
      "pros": ["High interpretability", "Fast", "Automatic feature elimination"],
      "cons": ["Assumes linearity", "May eliminate important features"],
      "parameters": {
        "alpha": "float, regularization strength (default: 1.0)",
        "max_iter": "int, maximum iterations (default: 1000)"
      }
    }
  },
  "total": 14,
  "grouped_by_input_output": {
    "numerical->numerical": {...},
    "numerical->categorical": {...},
    "categorical->numerical": {...},
    "categorical->categorical": {...}
  },
  "message": "All 14 advanced techniques ready"
}
```

---

### GET /techniques/{technique_id}

Obtiene información detallada de una técnica específica.

**Método:** GET  
**Parámetros:**
- `technique_id` (path, required): ID de la técnica (ej: "lasso", "random_forest_classifier", "relieff")

**Response (200 OK)**
```json
{
  "id": "lasso",
  "name": "LASSO",
  "category": "Numerical → Numerical",
  "description": "L1 regularization for automatic feature elimination",
  "mathematical_model": "min(||y - Xβ||² / (2n) + α||β||₁)",
  "complexity": "medium",
  "suitable_for_input": "numerical",
  "suitable_for_output": "numerical",
  "conditions_of_use": "Linear relationships, automatic elimination",
  "pros": ["High interpretability", "Fast"],
  "cons": ["Assumes linearity"],
  "parameters": {
    "alpha": "float",
    "max_iter": "int"
  },
  "metadata_type": "complete_technique_specification"
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Technique not found: invalid_technique"
}
```

---

### POST /techniques/recommend

Recomienda técnicas basadas en las características del dataset.

**Método:** POST  
**Autenticación:** No requerida

**Query Parameters:**
- `dataset_id` (required): ID del dataset cargado
- `target_variable` (required): Nombre de la columna objetivo

**Example URL:**
```
POST /api/v1/techniques/recommend?dataset_id=ds_abc123&target_variable=price
```

**Response (200 OK)**
```json
{
  "dataset_id": "ds_abc123",
  "input_type": "numerical",
  "output_type": "numerical",
  "recommended_techniques": {
    "lasso": {
      "id": "lasso",
      "name": "LASSO",
      "complexity": "medium"
    },
    "rfe": {
      "id": "rfe",
      "name": "Recursive Feature Elimination",
      "complexity": "high"
    }
  },
  "count": 2
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

**Response (400 Bad Request)**
```json
{
  "detail": "Target variable 'invalid_col' not found in dataset"
}
```

---

## Datasets

### POST /datasets/upload

Carga y valida un archivo CSV.

**Método:** POST  
**Autenticación:** No requerida  
**Content-Type:** multipart/form-data

**Parameters:**
- `file` (form-data, required): Archivo CSV

**Response (200 OK)**
```json
{
  "dataset_id": "ds_c36d2c96f811",
  "filename": "categorical_categorical.csv",
  "status": "success",
  "message": "Dataset validated. 2 notes.",
  "shape": [16, 5],
  "estimated_processing_time_seconds": 10
}
```

**Response (400 Bad Request)**
```json
{
  "detail": "File must be CSV format"
}
```

**Response (500 Internal Server Error)**
```json
{
  "detail": "Upload error: Invalid CSV format"
}
```

---

### GET /datasets

Lista todos los datasets cargados con paginación.

**Método:** GET  
**Autenticación:** No requerida

**Query Parameters:**
- `limit` (int, 1-100, default: 10): Número de datasets por página
- `offset` (int, ≥0, default: 0): Posición de inicio (para paginación)

**Example URLs:**
```
GET /api/v1/datasets
GET /api/v1/datasets?limit=10&offset=0
GET /api/v1/datasets?limit=25&offset=50
```

**Response (200 OK)**
```json
{
  "datasets": [
    {
      "dataset_id": "ds_c36d2c96f811",
      "filename": "ds_c36d2c96f811.csv",
      "original_filename": "categorical_categorical.csv",
      "shape": [16, 5],
      "total_rows": 16,
      "total_columns": 5,
      "uploaded_at": "2026-05-27T22:11:11.170474",
      "memory_usage_mb": 0.0048,
      "status": "ready"
    },
    {
      "dataset_id": "ds_abc123def45",
      "filename": "ds_abc123def45.csv",
      "original_filename": "numeric_data.csv",
      "shape": [1000, 20],
      "total_rows": 1000,
      "total_columns": 20,
      "uploaded_at": "2026-05-27T20:45:30.123456",
      "memory_usage_mb": 0.245,
      "status": "ready"
    }
  ],
  "count": 45,
  "limit": 10,
  "offset": 0
}
```

**Response (200 OK - Empty)**
```json
{
  "datasets": [],
  "count": 0,
  "limit": 10,
  "offset": 0
}
```

---

### GET /datasets/{dataset_id}/preview

Obtiene vista previa y metadatos del dataset.

**Método:** GET  
**Parámetros:**
- `dataset_id` (path, required): ID del dataset

**Response (200 OK)**
```json
{
  "dataset_id": "ds_c36d2c96f811",
  "filename": "categorical_categorical.csv",
  "shape": [16, 5],
  "columns": [],
  "memory_usage_mb": 0.0048,
  "uploaded_at": "2026-05-27T22:11:11.170474"
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

---

### GET /datasets/{dataset_id}/statistics

Obtiene estadísticas completas del dataset.

**Método:** GET  
**Parámetros:**
- `dataset_id` (path, required): ID del dataset

**Response (200 OK)**
```json
{
  "dataset_id": "ds_c36d2c96f811",
  "total_rows": 16,
  "total_columns": 5,
  "numerical_columns": ["col1", "col2"],
  "categorical_columns": ["col3", "col4", "col5"],
  "missing_values": {
    "col1": 0,
    "col2": 1,
    "col3": 0,
    "col4": 2,
    "col5": 0
  },
  "column_stats": {
    "col1": {
      "mean": 45.3,
      "std": 12.4,
      "min": 18.0,
      "max": 89.5
    },
    "col3": {
      "unique": 3,
      "most_common": "A"
    }
  }
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

---

### GET /datasets/{dataset_id}/quality-report

Obtiene análisis de calidad de datos y sugerencias de preprocesamiento.

**Método:** GET  
**Parámetros:**
- `dataset_id` (path, required): ID del dataset

**Response (200 OK)**
```json
{
  "dataset_id": "ds_c36d2c96f811",
  "summary": {
    "total_rows": 16,
    "total_columns": 5,
    "duplicates": 0,
    "missing_percentage": 3.1,
    "memory_mb": 0.0048
  },
  "preprocessing_suggestions": [
    {
      "type": "missing_values",
      "column": "col2",
      "severity": "low",
      "message": "Column col2 has 1 missing value (6%)"
    },
    {
      "type": "missing_values",
      "column": "col4",
      "severity": "medium",
      "message": "Column col4 has 2 missing values (12%)"
    }
  ]
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

---

### DELETE /datasets/{dataset_id}

Elimina un dataset y todos sus análisis asociados.

**Método:** DELETE  
**Parámetros:**
- `dataset_id` (path, required): ID del dataset a eliminar

**Response (200 OK)**
```json
{
  "message": "Dataset deleted successfully",
  "dataset_id": "ds_c36d2c96f811",
  "jobs_deleted": 3
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

---

## Análisis

### POST /analysis/execute

Ejecuta un análisis de selección de características en background.

**Método:** POST  
**Content-Type:** application/json

**Request Body:**
```json
{
  "dataset_id": "ds_c36d2c96f811",
  "technique": "relieff",
  "target_variable": "product_type",
  "n_features_to_select": 5,
  "test_size": 0.2,
  "random_state": 42,
  "parameters": {
    "n_neighbors": 10
  }
}
```

**Body Parameters:**
- `dataset_id` (string, required): ID del dataset
- `technique` (string, required): ID de la técnica (ej: "lasso", "random_forest_classifier")
- `target_variable` (string, required): Nombre de la columna objetivo
- `n_features_to_select` (int, 1-100, default: 10): Número de features a seleccionar
- `test_size` (float, 0.1-0.5, default: 0.2): Proporción de datos de prueba
- `random_state` (int, default: 42): Seed para reproducibilidad
- `parameters` (object, optional): Parámetros adicionales de la técnica

**Response (200 OK)**
```json
{
  "job_id": "job_xyz789",
  "status": "queued",
  "message": "Analysis job queued: job_xyz789",
  "estimated_time_seconds": 30
}
```

**Response (400 Bad Request)**
```json
{
  "detail": "Technique not found: invalid_technique"
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Dataset not found"
}
```

---

### GET /analysis/jobs

Lista historial de análisis con filtros y paginación.

**Método:** GET

**Query Parameters:**
- `dataset_id` (string, optional): Filtrar por dataset ID
- `status` (string, optional): Filtrar por estado (pending, processing, completed, failed)
- `limit` (int, 1-500, default: 50): Número de jobs por página
- `offset` (int, ≥0, default: 0): Posición de inicio (para paginación)

**Example URLs:**
```
GET /api/v1/analysis/jobs
GET /api/v1/analysis/jobs?limit=50&offset=0
GET /api/v1/analysis/jobs?status=completed
GET /api/v1/analysis/jobs?dataset_id=ds_c36d2c96f811
GET /api/v1/analysis/jobs?dataset_id=ds_c36d2c96f811&status=completed&limit=25
```

**Response (200 OK)**
```json
{
  "jobs": [
    {
      "job_id": "job_xyz789",
      "dataset_id": "ds_c36d2c96f811",
      "filename": "categorical_categorical.csv",
      "technique": "relieff",
      "target_variable": "product_type",
      "status": "completed",
      "created_at": "2026-05-27T22:20:00",
      "completed_at": "2026-05-27T22:20:08",
      "execution_time_seconds": 8.0,
      "selected_features": ["color", "size", "material"],
      "error_message": null
    },
    {
      "job_id": "job_abc456",
      "dataset_id": "ds_c36d2c96f811",
      "filename": "categorical_categorical.csv",
      "technique": "random_forest_classifier_cat",
      "target_variable": "product_type",
      "status": "processing",
      "created_at": "2026-05-27T22:25:00",
      "completed_at": null,
      "execution_time_seconds": null,
      "selected_features": null,
      "error_message": null
    }
  ],
  "count": 127,
  "limit": 50,
  "offset": 0
}
```

**Response (200 OK - Empty)**
```json
{
  "jobs": [],
  "count": 0,
  "limit": 50,
  "offset": 0
}
```

---

### GET /analysis/jobs/{job_id}

Obtiene el estado actual de un job.

**Método:** GET  
**Parámetros:**
- `job_id` (path, required): ID del job

**Response (200 OK)**
```json
{
  "job_id": "job_xyz789",
  "status": "completed",
  "progress_percentage": 100,
  "message": "Job is completed",
  "created_at": "2026-05-27T22:20:00",
  "updated_at": "2026-05-27T22:20:08",
  "completed_at": "2026-05-27T22:20:08",
  "error_message": null
}
```

**Response (200 OK - In Progress)**
```json
{
  "job_id": "job_abc456",
  "status": "processing",
  "progress_percentage": 45,
  "message": "Job is processing",
  "created_at": "2026-05-27T22:25:00",
  "updated_at": "2026-05-27T22:25:15",
  "completed_at": null,
  "error_message": null
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Job not found"
}
```

---

### GET /analysis/jobs/{job_id}/results

Obtiene los resultados completos de un análisis completado.

**Método:** GET  
**Parámetros:**
- `job_id` (path, required): ID del job

**Response (200 OK)**
```json
{
  "job_id": "job_xyz789",
  "dataset_id": "ds_c36d2c96f811",
  "technique_used": "relieff",
  "target_variable": "product_type",
  "selected_features": ["color", "size", "material"],
  "feature_importances": [
    {
      "feature_name": "color",
      "importance_score": 0.85,
      "rank": 1
    },
    {
      "feature_name": "size",
      "importance_score": 0.72,
      "rank": 2
    },
    {
      "feature_name": "material",
      "importance_score": 0.61,
      "rank": 3
    }
  ],
  "model_accuracy": 0.92,
  "model_precision": 0.89,
  "model_recall": 0.87,
  "model_f1": 0.88,
  "execution_time_seconds": 8.0,
  "created_at": "2026-05-27T22:20:00"
}
```

**Response (400 Bad Request)**
```json
{
  "detail": "Job status: processing"
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Job not found"
}
```

---

### DELETE /analysis/jobs/{job_id}

Elimina un job del historial.

**Método:** DELETE  
**Parámetros:**
- `job_id` (path, required): ID del job a eliminar

**Response (200 OK)**
```json
{
  "message": "Job deleted successfully",
  "job_id": "job_xyz789"
}
```

**Response (404 Not Found)**
```json
{
  "detail": "Job not found"
}
```

---

## Exportación

### POST /datasets/export

Exporta features seleccionadas como nuevo dataset.

**Método:** POST  
**Content-Type:** application/json

**Request Body:**
```json
{
  "job_id": "job_xyz789",
  "include_features": ["color", "size", "material"],
  "include_target": true,
  "format": "csv"
}
```

**Body Parameters:**
- `job_id` (string, required): ID del job con resultados
- `include_features` (array, required): Lista de features a incluir
- `include_target` (boolean, default: true): Incluir variable objetivo
- `format` (string, default: "csv"): Formato de exportación (csv, parquet, json)

**Response (200 OK)**
```json
{
  "file_name": "features_selected_abc123.csv",
  "file_size_mb": 0.012,
  "download_url": "/api/v1/files/download/abc123",
  "expires_in_hours": 24,
  "created_at": "2026-05-27T22:30:00"
}
```

**Response (400 Bad Request)**
```json
{
  "detail": "Job not completed or not found"
}
```

---

### GET /files/download/{file_id}

Descarga archivo exportado.

**Método:** GET  
**Parámetros:**
- `file_id` (path, required): ID del archivo a descargar

**Response (200 OK)**
Devuelve el archivo como attachment (CSV o Parquet)

**Response (404 Not Found)**
```json
{
  "detail": "File not found"
}
```

---

## Códigos de Estado

| Código | Significado | Casos de Uso |
|--------|------------|------------|
| **200** | OK | Solicitud exitosa |
| **400** | Bad Request | Parámetros inválidos, técnica no encontrada, target no en dataset |
| **404** | Not Found | Dataset/Job/Archivo no existe |
| **500** | Internal Server Error | Error en el servidor (CSV inválido, error de ejecución) |
| **503** | Service Unavailable | Base de datos desconectada |

---

## Paginación

Endpoints que soportan paginación: `/datasets`, `/analysis/jobs`

**Cálculos:**
```
offset = (page - 1) × limit
total_pages = ⌈ count ÷ limit ⌉
next_offset = offset + limit
prev_offset = offset - limit (si offset > 0)
```

**Ejemplo:**
```
GET /api/v1/datasets?limit=10&offset=0      # Página 1 (items 1-10)
GET /api/v1/datasets?limit=10&offset=10     # Página 2 (items 11-20)
GET /api/v1/datasets?limit=10&offset=20     # Página 3 (items 21-30)
```

---

## Técnicas Disponibles

**14 técnicas de selección de características:**

### Numérica → Numérica (3)
- `lasso` - LASSO Regression
- `rfe` - Recursive Feature Elimination
- `decision_trees_numeric` - Decision Trees Regressor

### Numérica → Categórica (4)
- `decision_trees_classifier` - Decision Trees Classifier
- `random_forest_classifier` - Random Forest Classifier
- `xgboost_classifier` - XGBoost Classifier
- `mutual_info_classif` - Mutual Information Classifier

### Categórica → Numérica (3)
- `catboost` - CatBoost Regressor
- `target_encoding_pearson` - Target Encoding + Pearson
- `decision_trees_regressor` - Decision Trees Regressor

### Categórica → Categórica (4)
- `decision_trees_classifier_cat` - Decision Trees Classifier
- `relieff` - ReliefF
- `mutual_info_classif_cat` - Mutual Information Classifier
- `random_forest_classifier_cat` - Random Forest Classifier

---

## Estados de Job

| Estado | Descripción |
|--------|------------|
| **pending** | Job creado, en cola |
| **processing** | Ejecutando análisis |
| **completed** | Análisis finalizado exitosamente |
| **failed** | Análisis falló con error |

---

## Estructura de Dataset ID y Job ID

- **Dataset ID:** `ds_` + 12 caracteres hexadecimales (ej: `ds_c36d2c96f811`)
- **Job ID:** `job_` + 12 caracteres hexadecimales (ej: `job_xyz789abc12`)

---

## Información de Contacto

- **Versión API:** 2.0.0
- **Tipo de servidor:** FastAPI + SQLite
- **Documentación interactiva:** `/api/docs` (Swagger UI)
- **Documentación alternativa:** `/api/redoc` (ReDoc)

