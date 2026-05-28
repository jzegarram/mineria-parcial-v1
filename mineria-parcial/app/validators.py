"""Data validation and quality checks for datasets."""

import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from enum import Enum


class ValidationLevel(str, Enum):
    """Validation strictness levels."""
    STRICT = "strict"
    MODERATE = "moderate"
    PERMISSIVE = "permissive"


class DataValidator:
    """Validates dataset quality and suitability for feature selection."""

    @staticmethod
    def validate_dataset(
        df: pd.DataFrame,
        target_variable: str,
        min_rows: int = 10,
        max_size_mb: int = 500,
        level: ValidationLevel = ValidationLevel.MODERATE
    ) -> Tuple[bool, List[str]]:
        """
        Comprehensive dataset validation.

        Returns:
            (is_valid, list_of_warnings_or_errors)
        """
        issues = []

        # 1. Basic structure checks
        if df.empty:
            issues.append("ERROR: Dataset is empty")
            return False, issues

        if df.shape[0] < min_rows:
            issues.append(f"ERROR: Dataset has {df.shape[0]} rows, minimum {min_rows} required")
            return False, issues

        # 2. Target variable checks (only if specified)
        if target_variable is not None:
            if target_variable not in df.columns:
                issues.append(f"ERROR: Target variable '{target_variable}' not found in dataset")
                return False, issues

            if df[target_variable].isnull().all():
                issues.append(f"ERROR: Target variable '{target_variable}' is completely null")
                return False, issues

        # 3. Missing values
        missing_pct = df.isnull().sum() / len(df) * 100
        high_missing = missing_pct[missing_pct > 50]

        if len(high_missing) > 0 and level == ValidationLevel.STRICT:
            for col in high_missing.index:
                issues.append(f"ERROR: Column '{col}' has {high_missing[col]:.1f}% missing values")
            return False, issues
        elif len(high_missing) > 0:
            for col in high_missing.index:
                issues.append(f"WARNING: Column '{col}' has {high_missing[col]:.1f}% missing values")

        # 4. Duplicate rows
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            dup_pct = duplicates / len(df) * 100
            if level == ValidationLevel.STRICT and dup_pct > 5:
                issues.append(f"ERROR: {duplicates} duplicate rows ({dup_pct:.1f}%)")
                return False, issues
            else:
                issues.append(f"WARNING: {duplicates} duplicate rows ({dup_pct:.1f}%)")

        # 5. Features with single value
        for col in df.columns:
            if df[col].nunique() == 1:
                if level == ValidationLevel.STRICT:
                    issues.append(f"ERROR: Column '{col}' has only one unique value")
                    return False, issues
                else:
                    issues.append(f"WARNING: Column '{col}' has only one unique value (no variance)")

        # 6. Data type consistency
        numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        if len(numerical_cols) == 0 and len(categorical_cols) == 0:
            issues.append("ERROR: No valid numerical or categorical features")
            return False, issues

        # 7. Outliers detection (Tukey's method for numeric columns)
        for col in numerical_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            outlier_pct = outliers / len(df) * 100

            if outliers > 0 and level == ValidationLevel.STRICT and outlier_pct > 10:
                issues.append(f"ERROR: Column '{col}' has {outliers} outliers ({outlier_pct:.1f}%)")
            elif outliers > 0:
                issues.append(f"WARNING: Column '{col}' has {outliers} outliers ({outlier_pct:.1f}%)")

        # 8. High cardinality categorical features
        for col in categorical_cols:
            unique_count = df[col].nunique()
            if unique_count > len(df) * 0.1:
                if level == ValidationLevel.STRICT:
                    issues.append(f"ERROR: Column '{col}' has high cardinality ({unique_count} unique)")
                else:
                    issues.append(f"WARNING: Column '{col}' has high cardinality ({unique_count} unique)")

        # 9. Multicollinearity warning (for numeric features)
        if len(numerical_cols) >= 2:
            corr_matrix = df[numerical_cols].corr().abs()
            high_corr = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    if corr_matrix.iloc[i, j] > 0.95:
                        col1, col2 = corr_matrix.columns[i], corr_matrix.columns[j]
                        high_corr.append(f"({col1}, {col2}): {corr_matrix.iloc[i, j]:.2f}")

            if high_corr and level == ValidationLevel.STRICT:
                issues.append(f"WARNING: High multicollinearity detected: {', '.join(high_corr[:3])}")

        return True, issues

    @staticmethod
    def get_data_summary(df: pd.DataFrame) -> Dict[str, Any]:
        """Get comprehensive data summary."""
        numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        return {
            "shape": (int(df.shape[0]), int(df.shape[1])),
            "numerical_features": numerical_cols,
            "categorical_features": categorical_cols,
            "missing_count": {col: int(count) for col, count in df.isnull().sum().to_dict().items()},
            "duplicate_rows": int(df.duplicated().sum()),
            "memory_usage_mb": float(df.memory_usage(deep=True).sum() / 1024 / 1024),
            "dtypes": df.dtypes.astype(str).to_dict(),
        }

    @staticmethod
    def suggest_preprocessing(
        df: pd.DataFrame,
        target_variable: str
    ) -> Dict[str, List[str]]:
        """Suggest preprocessing steps based on data quality."""
        suggestions = {
            "handle_missing": [],
            "handle_categorical": [],
            "handle_outliers": [],
            "feature_engineering": [],
        }

        # Missing values suggestions
        missing_cols = df.columns[df.isnull().any()].tolist()
        if missing_cols:
            suggestions["handle_missing"] = [
                f"Column '{col}': {df[col].isnull().sum()} missing values ({df[col].isnull().sum()/len(df)*100:.1f}%)"
                for col in missing_cols
            ]

        # Categorical suggestions
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        if categorical_cols:
            suggestions["handle_categorical"] = [
                f"Column '{col}': Encode or use CatBoost/ReliefF techniques"
                for col in categorical_cols
            ]

        # Outliers
        numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        outlier_cols = []
        for col in numerical_cols:
            Q1, Q3 = df[col].quantile([0.25, 0.75])
            outliers = ((df[col] < Q1 - 1.5 * (Q3 - Q1)) | (df[col] > Q3 + 1.5 * (Q3 - Q1))).sum()
            if outliers > 0:
                outlier_cols.append(f"Column '{col}': {outliers} outliers detected")

        suggestions["handle_outliers"] = outlier_cols

        return suggestions
