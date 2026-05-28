"""Export functionality for feature selection results."""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
import pandas as pd
from io import BytesIO, StringIO
import json
from app.feature_selection.engine import FeatureSelectionEngine
from app.feature_selection.normalized_response import NormalizedFeatureSelectionResponse

router = APIRouter(prefix="/api/export", tags=["export"])


@router.post("/reduced-dataset")
async def export_reduced_dataset(
    file: UploadFile = File(...),
    target_column: str = Form(None),
    technique: str = Form("random_forest_classifier"),
    k: int = Form(10),
    task_type: str = Form('classification'),
    format: str = Form('csv')  # 'csv' or 'json'
):
    """
    Execute feature selection and export reduced dataset.

    Args:
        file: CSV file with features and target
        target_column: Name of target column
        technique: Technique ID
        k: Number of features to select
        task_type: 'regression' or 'classification'
        format: Export format ('csv' or 'json')

    Returns:
        File download (CSV or JSON format)
    """
    try:
        if target_column is None:
            raise HTTPException(status_code=400, detail="target_column is required")

        # Read file
        contents = await file.read()
        df = pd.read_csv(StringIO(contents.decode()))

        if target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Column '{target_column}' not found")

        # Execute feature selection
        engine = FeatureSelectionEngine(df, target_column, task_type=task_type)
        result = engine.execute_analysis_normalized(
            technique=technique,
            k=k
        )

        # Get selected features + target
        selected_features = result.selected_features
        reduced_cols = selected_features + [target_column]

        # Create reduced dataset
        reduced_df = df[reduced_cols].copy()

        # Export based on format
        if format.lower() == 'json':
            output = BytesIO()
            reduced_df.to_json(output, orient='records')
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="application/json",
                headers={"Content-Disposition": "attachment; filename=reduced_dataset.json"}
            )
        else:  # CSV (default)
            output = BytesIO()
            reduced_df.to_csv(output, index=False)
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=reduced_dataset.csv"}
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feature-importance")
async def export_feature_importance(
    file: UploadFile = File(...),
    target_column: str = Form(None),
    technique: str = Form("random_forest_classifier"),
    k: int = Form(10),
    task_type: str = Form('classification'),
    format: str = Form('csv')
):
    """
    Execute feature selection and export feature importance ranking.

    Args:
        file: CSV file
        target_column: Target column name
        technique: Technique ID
        k: Number of features
        task_type: Task type
        format: Export format ('csv' or 'json')

    Returns:
        File download with feature ranking
    """
    try:
        if target_column is None:
            raise HTTPException(status_code=400, detail="target_column is required")

        # Read file
        contents = await file.read()
        df = pd.read_csv(StringIO(contents.decode()))

        if target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Column '{target_column}' not found")

        # Execute feature selection
        engine = FeatureSelectionEngine(df, target_column, task_type=task_type)
        result = engine.execute_analysis_normalized(
            technique=technique,
            k=k
        )

        # Create ranking dataframe
        ranking_data = []
        for rank in result.ranking:
            ranking_data.append({
                'rank': rank.rank,
                'feature': rank.feature,
                'raw_score': rank.raw_score,
                'normalized_score': rank.normalized_score,
                'selected': rank.selected
            })

        ranking_df = pd.DataFrame(ranking_data)

        # Export based on format
        if format.lower() == 'json':
            output = BytesIO()
            ranking_df.to_json(output, orient='records')
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="application/json",
                headers={"Content-Disposition": "attachment; filename=feature_ranking.json"}
            )
        else:  # CSV
            output = BytesIO()
            ranking_df.to_csv(output, index=False)
            output.seek(0)

            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=feature_ranking.csv"}
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis-summary")
async def export_analysis_summary(
    file: UploadFile = File(...),
    target_column: str = Form(None),
    technique: str = Form("random_forest_classifier"),
    k: int = Form(10),
    task_type: str = Form('classification')
):
    """
    Execute feature selection and export analysis summary as JSON.

    Returns:
        JSON file with complete analysis results
    """
    try:
        if target_column is None:
            raise HTTPException(status_code=400, detail="target_column is required")

        # Read file
        contents = await file.read()
        df = pd.read_csv(StringIO(contents.decode()))

        if target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Column '{target_column}' not found")

        # Execute feature selection
        engine = FeatureSelectionEngine(df, target_column, task_type=task_type)
        result = engine.execute_analysis_normalized(
            technique=technique,
            k=k
        )

        # Create summary
        summary = {
            'dataset_info': {
                'rows': len(df),
                'total_features': len(df.columns) - 1,  # Exclude target
                'target_column': target_column
            },
            'analysis_config': {
                'technique': result.method,
                'input_type': result.input_type.value,
                'target_type': result.target_type.value,
                'task_type': result.task_type.value,
                'selection_type': result.selection_type.value,
                'score_type': result.score_type.value
            },
            'results': {
                'num_selected': len(result.selected_features),
                'selected_features': result.selected_features,
                'num_total_features_ranked': len(result.ranking),
                'execution_time_ms': result.metadata.execution_time_ms,
                'warnings': result.metadata.warnings
            },
            'feature_ranking': [
                {
                    'rank': r.rank,
                    'feature': r.feature,
                    'raw_score': r.raw_score,
                    'normalized_score': r.normalized_score,
                    'selected': r.selected
                }
                for r in result.ranking
            ]
        }

        # Convert to JSON
        summary_json = json.dumps(summary, indent=2)
        output = BytesIO(summary_json.encode('utf-8'))

        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=analysis_summary.json"}
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
