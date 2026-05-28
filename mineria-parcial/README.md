# Advanced Feature Selection Mining API

**Production-ready API for applying 14 advanced machine learning techniques to feature selection in mining datasets.**

## 🎯 Overview

This API is designed to serve as the backend for a comprehensive data science platform with:
- Dataset ingestion and validation
- 14 advanced feature selection techniques
- Mathematical model documentation for each technique
- Preprocessing recommendations
- Export of selected features

## 📦 System Requirements

- **Python**: 3.10+
- **Database**: PostgreSQL 12+ (or SQLite for dev)
- **Memory**: 2GB+ recommended for medium datasets
- **Disk**: 1GB+ for uploads

### Installation

**Option 1: Docker (Recommended)**

```bash
docker-compose up --build
```

**Option 2: Local Installation**

```bash
# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r config/requirements.txt

# Run migrations (if using Alembic)
# alembic upgrade head

# Start server
cd app
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## 📚 Documentation

- **Interactive Docs**: `http://localhost:8000/api/docs` (Swagger UI)
- **ReDoc**: `http://localhost:8000/api/redoc`
- **Health Check**: `http://localhost:8000/health`
- **API Root**: `http://localhost:8000/`

## 🎯 The 14 Advanced Techniques

### 📊 Numerical → Numerical (Regression) - 3 Techniques

| Technique | Equation | Best For |
|-----------|----------|----------|
| **LASSO** | min(‖y - Xβ‖²/(2n) + α‖β‖₁) | Linear relationships, automatic feature elimination |
| **RFE** | Iterative elimination based on model importance | Stable feature selection with any model |
| **Decision Trees** | Gini/Information Gain minimization | Non-linear patterns, interpretability |

### 📊 Numerical → Categorical (Classification) - 4 Techniques

| Technique | Focus | Use Case |
|-----------|-------|----------|
| **Decision Trees** | Entropy-based splits | Interpretable classification |
| **Random Forest** | Bootstrap aggregating | Robust, handles interactions |
| **XGBoost** | Gradient boosting with regularization | High predictive power, competitions |
| **Mutual Information** | Statistical dependency | Non-linear relationships |

### 🏷️ Categorical → Numerical (Regression) - 3 Techniques

| Technique | Approach | Strength |
|-----------|----------|----------|
| **CatBoost** | Native categorical handling | Optimized for tabular data |
| **Target Encoding + Pearson** | Encode→Correlate | Fast, interpretable |
| **Decision Trees** | Direct categorical splits | No encoding needed |

### 🏷️ Categorical → Categorical (Classification) - 4 Techniques

| Technique | Method | Advantage |
|-----------|--------|-----------|
| **Decision Trees** | Entropy-based | Interpretable, handles mixed types |
| **ReliefF** | Distance-based relief | Captures feature interactions |
| **Mutual Information** | Information-theoretic | Finds complex dependencies |
| **Random Forest** | Bootstrap ensemble | Robust and stable |

## 🚀 Quick Start

### 1. Upload Dataset

```bash
curl -X POST http://localhost:8000/api/v1/datasets/upload \
  -F "file=@your_dataset.csv"
```

**Response:**
```json
{
  "dataset_id": "ds_abc123",
  "status": "success",
  "shape": [1000, 15],
  "message": "Dataset validated"
}
```

### 2. List Available Techniques

```bash
curl http://localhost:8000/api/v1/techniques
```

Returns all 14 techniques with:
- Mathematical models
- Complexity levels
- Suitable input/output types
- Conditions of use
- Parameters
- Pros and cons

### 3. Get Dataset Statistics

```bash
curl http://localhost:8000/api/v1/datasets/{dataset_id}/statistics
```

Returns:
- Column types
- Missing values
- Statistical summary
- Data quality report

### 4. Get Recommendations

```bash
curl -X POST http://localhost:8000/api/v1/techniques/recommend \
  -d "dataset_id=ds_abc123&target_variable=price"
```

Recommends suitable techniques based on data types.

### 5. Execute Analysis

```bash
curl -X POST http://localhost:8000/api/v1/analysis/execute \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "ds_abc123",
    "technique": "random_forest_classifier",
    "target_variable": "price",
    "n_features_to_select": 10
  }'
```

Returns:
```json
{
  "job_id": "job_xyz789",
  "status": "queued",
  "estimated_time_seconds": 30
}
```

### 6. Check Results

```bash
curl http://localhost:8000/api/v1/analysis/jobs/{job_id}/results
```

Returns:
- Selected features
- Feature importances
- Model metrics (accuracy, precision, recall, F1)
- Execution time

### 7. Export Results

```bash
curl -X POST http://localhost:8000/api/v1/datasets/export \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job_xyz789",
    "include_features": ["feature1", "feature2", "feature3"],
    "include_target": true,
    "format": "csv"
  }'
```

## 📋 API Endpoints

### Techniques (Meta)
- `GET /api/v1/techniques` - List all 14 techniques
- `GET /api/v1/techniques/{id}` - Get technique details
- `POST /api/v1/techniques/recommend` - Get recommendations

### Datasets
- `POST /api/v1/datasets/upload` - Upload CSV
- `GET /api/v1/datasets/{id}/preview` - Get preview
- `GET /api/v1/datasets/{id}/statistics` - Get statistics
- `GET /api/v1/datasets/{id}/quality-report` - Get quality analysis

### Analysis
- `POST /api/v1/analysis/execute` - Start feature selection
- `GET /api/v1/analysis/jobs/{id}` - Get job status
- `GET /api/v1/analysis/jobs/{id}/results` - Get results

### Export
- `POST /api/v1/datasets/export` - Export selected features
- `GET /api/v1/files/download/{id}` - Download file

## 🏗️ Architecture

### Single Responsibility Design

```
app/
├── main.py                          # FastAPI application
├── models.py                        # Database models (unified)
├── validators.py                    # Data validation layer
├── technique_metadata.py            # 14 techniques metadata
├── feature_api.py                   # API endpoints (request/response)
├── feature_selection/
│   ├── engine.py                    # Orchestration logic
│   ├── techniques_implementation.py # 14 technique implementations
│   └── utils.py                     # Helper functions
└── csv_handler.py                   # CSV utilities
```

### Each Module Has Single Responsibility

- **models.py**: Database schema only
- **validators.py**: Data quality checks only
- **technique_metadata.py**: Documentation and metadata
- **techniques_implementation.py**: ML algorithm implementations
- **engine.py**: Workflow orchestration
- **feature_api.py**: HTTP request handling

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run baseload tests (validate 14 techniques)
pytest tests/test_baseload.py -v

# Run API tests
pytest tests/test_api.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

## 📊 Data Validation

The API validates datasets before analysis:

✓ Minimum rows (10)
✓ No completely missing columns
✓ Data type detection
✓ Duplicate row detection
✓ Outlier identification
✓ High cardinality warnings
✓ Multicollinearity detection

Preprocessing suggestions are provided automatically.

## 🔧 Configuration

Create `config/.env`:

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/mining_db
API_HOST=0.0.0.0
API_PORT=8000
ENVIRONMENT=production
```

See `config/.env.example` for all options.

## 📦 Dependencies

### Core
- FastAPI 0.109.0
- SQLAlchemy 2.0.25
- PostgreSQL adapter (psycopg2)

### ML Libraries
- scikit-learn 1.3.2
- XGBoost 2.0.3
- pandas 2.1.4
- numpy 1.26.2

### Optional
- CatBoost (for categorical boosting)
- scikit-rebate (for ReliefF)

Install optional: `pip install catboost scikit-rebate`

## 📈 Performance

| Dataset Size | Expected Time |
|--------------|---------------|
| 100 rows × 10 cols | < 1s |
| 1,000 rows × 50 cols | 2-10s |
| 10,000 rows × 100 cols | 15-60s |
| 100,000 rows × 200 cols | 2-5 min |

Times vary by technique complexity and hardware.

## 🐳 Docker Compose

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pass@postgres:5432/mining_db
    depends_on:
      - postgres

  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: mining_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## 🤝 Frontend Integration

This API expects a frontend that:

1. **Displays all 14 techniques** with their mathematical models
2. **Shows data quality** assessment before analysis
3. **Allows technique selection** with conditions of use
4. **Displays results** with feature importance visualizations
5. **Exports processed datasets** in CSV/Parquet format

### Required Frontend Features

- Drag-drop file upload
- Data exploration views
- Technique comparison matrix
- Real-time progress tracking
- Feature importance charts
- Dataset download

## 📝 Environment Variables

```
DATABASE_URL          # PostgreSQL connection string
API_HOST             # Bind address (default: 0.0.0.0)
API_PORT             # Port (default: 8000)
ENVIRONMENT          # development/production
MAX_CONCURRENT_JOBS  # Concurrent analysis limit (default: 10)
JOB_TIMEOUT_SECONDS  # Analysis timeout (default: 300)
UPLOAD_DIR          # Upload directory (default: ./uploads)
```

## 🐛 Troubleshooting

**Database connection fails:**
```bash
# Check PostgreSQL is running
psql postgresql://user:password@localhost:5432/mining_db
```

**CatBoost import error (macOS M1):**
```bash
# Use Docker instead or:
pip install catboost --no-cache-dir
```

**Port 8000 in use:**
```bash
# Change port:
python -m uvicorn app.main:app --port 8001
```

## 📄 License

Proprietary - Academic/Corporate Project

## 👨‍💻 Development

**Last Updated**: 2026-05-27  
**Version**: 2.0.0  
**Status**: Production Ready ✅

### Key Improvements (v2.0)

✓ All 14 techniques fully implemented and tested  
✓ Single Responsibility Principle throughout  
✓ Complete metadata for every technique  
✓ Data validation and quality reports  
✓ Clean, modular architecture  
✓ Comprehensive test suite  
✓ Frontend-ready API design
