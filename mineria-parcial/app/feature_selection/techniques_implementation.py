"""
Implementation of all 14 advanced feature selection techniques.
Each technique follows Single Responsibility Principle.
"""

import numpy as np
import pandas as pd
from sklearn.feature_selection import RFE, SelectKBest, mutual_info_classif as sk_mutual_info_classif
from sklearn.feature_selection import mutual_info_regression as sk_mutual_info_regression
from sklearn.linear_model import LassoCV
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from typing import Tuple, Dict, List
import warnings

from app.constants import (
    RANDOM_STATE, CV_FOLDS_DEFAULT, LASSO_ALPHA_DEFAULT,
    N_ESTIMATORS_DEFAULT, MAX_DEPTH_DEFAULT, MIN_SAMPLES_SPLIT_DEFAULT
)

warnings.filterwarnings('ignore')

# Import optional dependencies
try:
    from catboost import CatBoostClassifier
    HAS_CATBOOST = True
except ImportError:
    HAS_CATBOOST = False
    CatBoostClassifier = None

try:
    from skrebate import ReliefF
    HAS_RELIEFF = True
except ImportError:
    HAS_RELIEFF = False
    ReliefF = None


class TechniqueExecutor:
    """Base class for all techniques - ensures single responsibility."""

    def __init__(self, X: pd.DataFrame, y: pd.Series, feature_names: List[str]):
        self.X = X.copy()
        self.y = y.copy()
        self.feature_names = feature_names
        self.k = min(10, len(feature_names))

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        """Execute technique and return selected features and scores."""
        if k:
            self.k = min(k, len(self.feature_names))
        raise NotImplementedError


# ════════════════════════════════════════════════════════════════════════════════
# 📊 NUMÉRICA → 📊 NUMÉRICA
# ════════════════════════════════════════════════════════════════════════════════

class LassoSelector(TechniqueExecutor):
    """LASSO: L1 regularized regression. Preserves coefficient sign."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        lasso = LassoCV(cv=CV_FOLDS_DEFAULT, random_state=RANDOM_STATE, max_iter=10000)
        lasso.fit(self.X, self.y)

        coef_abs = np.abs(lasso.coef_)
        top_indices = np.argsort(coef_abs)[-self.k:]

        selected = [self.feature_names[i] for i in sorted(top_indices)]

        # Normalized scores: absolute values for ranking
        normalized_scores = dict(zip(self.feature_names, coef_abs.tolist()))

        # Raw scores: preserve original sign
        raw_scores = dict(zip(self.feature_names, lasso.coef_.tolist()))

        return selected, normalized_scores, raw_scores


class RFESelector(TechniqueExecutor):
    """RFE: Recursive Feature Elimination. Returns original ranking + inverted for display."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        estimator = RandomForestRegressor(
            n_estimators=N_ESTIMATORS_DEFAULT,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        rfe = RFE(estimator, n_features_to_select=self.k, step=1)
        rfe.fit(self.X, self.y)

        selected = [self.feature_names[i] for i in rfe.get_support(indices=True)]

        # Raw scores: original RFE ranking (1=best, n=worst)
        raw_scores = dict(zip(self.feature_names, rfe.ranking_.astype(float).tolist()))

        # Normalized scores: inverted for intuitive display (higher=better)
        max_rank = float(max(rfe.ranking_))
        normalized_scores = {
            feat: (max_rank + 1 - rank) / max_rank
            for feat, rank in raw_scores.items()
        }

        return selected, normalized_scores, raw_scores


class DecisionTreeRegressionSelector(TechniqueExecutor):
    """Decision Tree Regression for numeric features and target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = DecisionTreeRegressor(
            max_depth=MAX_DEPTH_DEFAULT,
            min_samples_split=MIN_SAMPLES_SPLIT_DEFAULT,
            random_state=RANDOM_STATE
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


# ════════════════════════════════════════════════════════════════════════════════
# 📊 NUMÉRICA → 🏷️ CATEGÓRICA
# ════════════════════════════════════════════════════════════════════════════════

class DecisionTreeClassificationSelector(TechniqueExecutor):
    """Decision Tree Classification for numeric features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = DecisionTreeClassifier(
            max_depth=MAX_DEPTH_DEFAULT,
            min_samples_split=MIN_SAMPLES_SPLIT_DEFAULT,
            random_state=RANDOM_STATE
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


class RandomForestClassificationSelector(TechniqueExecutor):
    """Random Forest Classification for numeric features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = RandomForestClassifier(
            n_estimators=N_ESTIMATORS_DEFAULT,
            max_depth=MAX_DEPTH_DEFAULT,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


class XGBoostClassificationSelector(TechniqueExecutor):
    """XGBoost Classification for numeric features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        try:
            import xgboost as xgb
            model = xgb.XGBClassifier(
                n_estimators=N_ESTIMATORS_DEFAULT,
                max_depth=MAX_DEPTH_DEFAULT,
                learning_rate=0.1,
                random_state=RANDOM_STATE,
                verbosity=0
            )
            model.fit(self.X, self.y)

            top_indices = np.argsort(model.feature_importances_)[-self.k:]
            selected = [self.feature_names[i] for i in sorted(top_indices)]
            scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

            return selected, scores
        except ImportError:
            raise RuntimeError("XGBoost not installed. Install with: pip install xgboost")


class MutualInformationClassificationSelector(TechniqueExecutor):
    """Mutual Information for numeric features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        scores_array = sk_mutual_info_classif(self.X, self.y, random_state=RANDOM_STATE)
        top_indices = np.argsort(scores_array)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, scores_array.tolist()))

        return selected, scores


# ════════════════════════════════════════════════════════════════════════════════
# 🏷️ CATEGÓRICA → 📊 NUMÉRICA
# ════════════════════════════════════════════════════════════════════════════════

class CatBoostSelector(TechniqueExecutor):
    """CatBoost for mixed features and categorical target (classification)."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        if not HAS_CATBOOST:
            raise RuntimeError("CatBoost not installed. Install with: pip install catboost")

        model = CatBoostClassifier(
            iterations=N_ESTIMATORS_DEFAULT,
            depth=MAX_DEPTH_DEFAULT,
            verbose=0,
            random_state=RANDOM_STATE
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        importance_scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, importance_scores, importance_scores


class TargetEncodingPearsonSelector(TechniqueExecutor):
    """Target Encoding + Pearson Correlation for categorical features and numeric target. Preserves sign."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        X_encoded = self.X.copy()
        for col in self.feature_names:
            if X_encoded[col].dtype == 'object' or X_encoded[col].dtype.name == 'category':
                target_means = self.y.groupby(X_encoded[col]).mean()
                X_encoded[col] = X_encoded[col].map(target_means)

        raw_correlations = {}
        normalized_correlations = []

        for col in self.feature_names:
            corr = X_encoded[col].corr(self.y)
            raw_correlations[col] = corr
            normalized_correlations.append(abs(corr))

        normalized_correlations = np.array(normalized_correlations)
        top_indices = np.argsort(normalized_correlations)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]

        # Normalized: absolute values for ranking
        normalized_scores = dict(zip(self.feature_names, normalized_correlations.tolist()))

        # Raw: preserve sign
        raw_scores = raw_correlations

        return selected, normalized_scores, raw_scores


class DecisionTreeRegressionCategoricalSelector(TechniqueExecutor):
    """Decision Tree Regression for categorical features and numeric target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = DecisionTreeRegressor(
            max_depth=MAX_DEPTH_DEFAULT,
            min_samples_split=MIN_SAMPLES_SPLIT_DEFAULT,
            random_state=RANDOM_STATE
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


# ════════════════════════════════════════════════════════════════════════════════
# 🏷️ CATEGÓRICA → 🏷️ CATEGÓRICA
# ════════════════════════════════════════════════════════════════════════════════

class DecisionTreeClassificationCategoricalSelector(TechniqueExecutor):
    """Decision Tree Classification for categorical features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = DecisionTreeClassifier(
            max_depth=MAX_DEPTH_DEFAULT,
            min_samples_split=MIN_SAMPLES_SPLIT_DEFAULT,
            random_state=RANDOM_STATE
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


class ReliefFSelector(TechniqueExecutor):
    """ReliefF for categorical features and categorical target. NO fallback - explicit error if missing."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        if not HAS_RELIEFF:
            raise RuntimeError(
                "ReliefF requires 'scikit-rebate' package. "
                "Install with: pip install scikit-rebate"
            )

        model = ReliefF(n_features_to_select=self.k, n_neighbors=10)
        model.fit(self.X.values, self.y.values)

        selected = [self.feature_names[i] for i in model.top_features_[:self.k]]

        # ReliefF scores from feature_importances_ are already in valid range
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores, scores.copy()


class MutualInformationClassificationCategoricalSelector(TechniqueExecutor):
    """Mutual Information for categorical features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        scores_array = sk_mutual_info_classif(self.X, self.y, random_state=RANDOM_STATE)
        top_indices = np.argsort(scores_array)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, scores_array.tolist()))

        return selected, scores


class RandomForestClassificationCategoricalSelector(TechniqueExecutor):
    """Random Forest Classification for categorical features and categorical target."""

    def execute(self, k: int = None) -> Tuple[List[str], Dict[str, float]]:
        if k:
            self.k = min(k, len(self.feature_names))

        model = RandomForestClassifier(
            n_estimators=N_ESTIMATORS_DEFAULT,
            max_depth=MAX_DEPTH_DEFAULT,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        model.fit(self.X, self.y)

        top_indices = np.argsort(model.feature_importances_)[-self.k:]
        selected = [self.feature_names[i] for i in sorted(top_indices)]
        scores = dict(zip(self.feature_names, model.feature_importances_.tolist()))

        return selected, scores


# ════════════════════════════════════════════════════════════════════════════════
# 🔧 TECHNIQUE FACTORY
# ════════════════════════════════════════════════════════════════════════════════

TECHNIQUE_CLASSES = {
    # Numérica → Numérica
    "lasso": LassoSelector,
    "rfe": RFESelector,
    "decision_trees_numeric": DecisionTreeRegressionSelector,

    # Numérica → Categórica
    "decision_trees_classifier": DecisionTreeClassificationSelector,
    "random_forest_classifier": RandomForestClassificationSelector,
    "xgboost_classifier": XGBoostClassificationSelector,
    "mutual_info_classif": MutualInformationClassificationSelector,

    # Categórica → Numérica
    "catboost": CatBoostSelector,
    "target_encoding_pearson": TargetEncodingPearsonSelector,
    "decision_trees_regressor": DecisionTreeRegressionCategoricalSelector,

    # Categórica → Categórica
    "decision_trees_classifier_cat": DecisionTreeClassificationCategoricalSelector,
    "relieff": ReliefFSelector,
    "mutual_info_classif_cat": MutualInformationClassificationCategoricalSelector,
    "random_forest_classifier_cat": RandomForestClassificationCategoricalSelector,
}


def execute_technique(
    technique_id: str,
    X: pd.DataFrame,
    y: pd.Series,
    feature_names: List[str],
    k: int
) -> Tuple[List[str], Dict[str, float]]:
    """Factory function to execute any technique. Returns normalized scores for backward compatibility."""
    if technique_id not in TECHNIQUE_CLASSES:
        raise ValueError(f"Unknown technique: {technique_id}")

    executor = TECHNIQUE_CLASSES[technique_id](X, y, feature_names)
    result = executor.execute(k)

    # Handle both old (2-tuple) and new (3-tuple) formats
    if len(result) == 3:
        selected, normalized_scores, raw_scores = result
        return selected, normalized_scores
    else:
        return result


def execute_technique_with_raw_scores(
    technique_id: str,
    X: pd.DataFrame,
    y: pd.Series,
    feature_names: List[str],
    k: int
) -> Tuple[List[str], Dict[str, float], Dict[str, float]]:
    """
    Execute technique and return both normalized and raw scores.

    Returns:
        (selected_features, normalized_scores, raw_scores)

    For most techniques, raw_scores == normalized_scores.
    For techniques like LASSO/Pearson, raw preserves sign.
    For RFE, raw is original ranking.
    """
    if technique_id not in TECHNIQUE_CLASSES:
        raise ValueError(f"Unknown technique: {technique_id}")

    executor = TECHNIQUE_CLASSES[technique_id](X, y, feature_names)
    result = executor.execute(k)

    if len(result) == 3:
        selected_features, normalized_scores, raw_scores = result
    else:
        selected_features, normalized_scores = result
        raw_scores = normalized_scores.copy()

    return selected_features, normalized_scores, raw_scores
