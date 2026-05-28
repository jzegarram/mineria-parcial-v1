"""
Metadata and documentation for all 14 advanced feature selection techniques.

Each technique includes:
- Mathematical model
- Conditions of use
- Parameters
- Complexity
"""

from pydantic import BaseModel
from typing import Dict, Any, List
from enum import Enum


class ComplexityLevel(str, Enum):
    """Complexity classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TechniqueMetadata(BaseModel):
    """Complete metadata for a feature selection technique."""
    id: str
    name: str
    description: str
    suitable_for_input: str
    suitable_for_output: str
    mathematical_model: str
    complexity: ComplexityLevel
    execution_time_seconds: str
    parameters: Dict[str, str]
    conditions_of_use: str
    pros: List[str]
    cons: List[str]
    reference: str
    method_type: str  # "filter", "wrapper", or "embedded"
    alternative_algorithms: List[str]  # Alternative or classic algorithms


# ════════════════════════════════════════════════════════════════════════════════
# 📊 NUMÉRICA → 📊 NUMÉRICA (REGRESIÓN)
# ════════════════════════════════════════════════════════════════════════════════

LASSO_META = TechniqueMetadata(
    id="lasso",
    name="LASSO (Least Absolute Shrinkage and Selection Operator)",
    description="Regresión lineal con regularización L1 que penaliza coeficientes grandes, llevando muchos a cero.",
    suitable_for_input="numerical",
    suitable_for_output="numerical",
    mathematical_model="min(||y - Xβ||² / (2n) + α||β||₁)",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="5-15 segundos",
    parameters={"alpha": "Parameter de regularización (0.01)", "cv_folds": "Validación cruzada (5)"},
    conditions_of_use="✓ Datos numéricos continuos\n✓ Relaciones lineales entre features y target\n✓ Datasets medianos (< 100k filas)\n✗ No maneja colinealidad perfecta bien",
    pros=["Interpetabilidad alta", "Rápido en datasets grandes", "Elimina features automáticamente"],
    cons=["Asume linealidad", "Sensible a escalado", "No captura interacciones"],
    reference="Tibshirani, R. (1996). Regression Shrinkage and Selection via the Lasso",
    method_type="embedded",
    alternative_algorithms=["ElasticNet", "Ridge Regression", "SVM con penalización L1"]
)

RFE_META = TechniqueMetadata(
    id="rfe",
    name="RFE (Recursive Feature Elimination)",
    description="Elimina features recursivamente basado en importancia del modelo, hasta seleccionar k features.",
    suitable_for_input="numerical",
    suitable_for_output="numerical",
    mathematical_model="Iterativamente: Fit(X) → Rank(features) → Remove(lowest ranked) → Repeat",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="10-30 segundos",
    parameters={"estimator": "RandomForestRegressor", "step": "Features a eliminar por iteración (1)"},
    conditions_of_use="✓ Funciona con cualquier modelo\n✓ Datos numéricos\n✓ Interacciones entre features\n✗ Computacionalmente costoso",
    pros=["Agnóstico al modelo", "Captura interacciones", "Estable"],
    cons=["Lento en muchas features", "Sesgo hacia features correlacionadas", "Requiere ajuste de estimador"],
    reference="Guyon, I., et al. (2002). Gene Selection for Cancer Classification using Support Vector Machines",
    method_type="wrapper",
    alternative_algorithms=["Sequential Forward Selection", "Sequential Backward Selection", "Algoritmos genéticos", "PSO/GRASP"]
)

DECISION_TREES_NUMERIC_META = TechniqueMetadata(
    id="decision_trees_numeric",
    name="Árboles de Decisión (Regresión)",
    description="Árbol de decisión que particiona recursivamente el espacio de features para minimizar varianza.",
    suitable_for_input="numerical",
    suitable_for_output="numerical",
    mathematical_model="Gini/Information Gain: IG(S,A) = H(S) - Σ(|Sv|/|S|)·H(Sv)",
    complexity=ComplexityLevel.LOW,
    execution_time_seconds="5-10 segundos",
    parameters={"max_depth": "Profundidad máxima (10)", "min_samples_split": "Muestras mínimas (5)"},
    conditions_of_use="✓ Datos numéricos\n✓ Relaciones no-lineales\n✓ Rápido\n✗ Propenso a overfitting",
    pros=["Muy rápido", "Captura no-linealidades", "Interpretable"],
    cons=["Overfitting", "Sensible a outliers", "Sesgo hacia features de alta cardinalidad"],
    reference="Breiman, L., et al. (1984). Classification and Regression Trees",
    method_type="embedded",
    alternative_algorithms=["Random Forest", "Gradient Boosting", "Ensemble Methods"]
)

# ════════════════════════════════════════════════════════════════════════════════
# 📊 NUMÉRICA → 🏷️ CATEGÓRICA (CLASIFICACIÓN)
# ════════════════════════════════════════════════════════════════════════════════

DECISION_TREES_CLASSIFIER_META = TechniqueMetadata(
    id="decision_trees_classifier",
    name="Árboles de Decisión (Clasificación)",
    description="Árbol de decisión que particiona el espacio de features para minimizar entropía/Gini.",
    suitable_for_input="numerical",
    suitable_for_output="categorical",
    mathematical_model="Gini = 1 - Σ(pᵢ²) | Entropy = -Σ(pᵢ·log₂(pᵢ))",
    complexity=ComplexityLevel.LOW,
    execution_time_seconds="5-10 segundos",
    parameters={"max_depth": "Profundidad máxima (10)", "min_samples_split": "Muestras mínimas (5)"},
    conditions_of_use="✓ Datos numéricos\n✓ Problemas multiclase\n✓ Rápido\n✗ Propenso a overfitting",
    pros=["Interpretable", "Rápido", "Maneja multiclase"],
    cons=["Overfitting", "Inestable", "Sesgo hacia features dominantes"],
    reference="Breiman, L., et al. (1984). Classification and Regression Trees",
    method_type="embedded",
    alternative_algorithms=["Random Forest", "Gradient Boosting", "Ensemble Methods"]
)

RANDOM_FOREST_CLASSIFIER_META = TechniqueMetadata(
    id="random_forest_classifier",
    name="Random Forest (Clasificación)",
    description="Ensemble de árboles de decisión entrenados en muestras bootstrap para clasificación.",
    suitable_for_input="numerical",
    suitable_for_output="categorical",
    mathematical_model="P(y|X) = (1/B)·Σ(Tᵦ(X)) donde B es número de árboles",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="10-30 segundos",
    parameters={"n_estimators": "Número de árboles (100)", "max_depth": "Profundidad máxima (10)"},
    conditions_of_use="✓ Datos numéricos\n✓ Relaciones complejas\n✓ Robusto a outliers\n✗ Menos interpretable",
    pros=["Robusto", "No requiere escalado", "Captura interacciones"],
    cons=["Menos interpretable", "Lento en features muy grandes", "Sesgado hacia features importantes"],
    reference="Breiman, L. (2001). Random Forests",
    method_type="embedded",
    alternative_algorithms=["Gradient Boosting", "XGBoost", "LightGBM"]
)

XGBOOST_CLASSIFIER_META = TechniqueMetadata(
    id="xgboost_classifier",
    name="XGBoost (Extreme Gradient Boosting)",
    description="Gradient boosting regulado con penalización L1/L2 para clasificación con mejor rendimiento.",
    suitable_for_input="numerical",
    suitable_for_output="categorical",
    mathematical_model="ŷ = Σ(fₖ(xᵢ)) donde fₖ son árboles, Loss + Regularization",
    complexity=ComplexityLevel.HIGH,
    execution_time_seconds="15-45 segundos",
    parameters={"n_estimators": "Número de boosting rounds (100)", "max_depth": "Profundidad (6)", "learning_rate": "Tasa de aprendizaje (0.1)"},
    conditions_of_use="✓ Datos numéricos\n✓ Datasets grandes\n✓ Competiciones ML\n✗ Difícil de interpretar",
    pros=["Mejor rendimiento predictivo", "Regularización integrada", "Maneja datos desbalanceados"],
    cons=["Complejo", "Requiere ajuste fino", "Lento en CPU"],
    reference="Chen, T. & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System",
    method_type="embedded",
    alternative_algorithms=["LightGBM", "CatBoost", "Gradient Boosting"]
)

MUTUAL_INFORMATION_CLASSIF_META = TechniqueMetadata(
    id="mutual_info_classif",
    name="Mutual Information (Clasificación)",
    description="Mide dependencia estadística entre features y target, capturando relaciones no-lineales.",
    suitable_for_input="numerical",
    suitable_for_output="categorical",
    mathematical_model="MI(X;Y) = Σ P(x,y)·log(P(x,y)/(P(x)P(y)))",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="5-15 segundos",
    parameters={"discretization": "Estrategia discretización (auto)"},
    conditions_of_use="✓ Captura no-linealidades\n✓ Independiente de monotonicidad\n✓ Rápido\n✗ Requiere discretización",
    pros=["Captura relaciones complejas", "No paramétrico", "Rápido"],
    cons=["Requiere discretización", "Sesgado hacia features discretas", "Menos estable"],
    reference="Shannon, C. E. (1948). A Mathematical Theory of Communication",
    method_type="filter",
    alternative_algorithms=["ANOVA (F-score)", "Correlación de Pearson", "Chi-cuadrado"]
)

# ════════════════════════════════════════════════════════════════════════════════
# 🏷️ CATEGÓRICA → 📊 NUMÉRICA (REGRESIÓN CON FEATURES CATEGÓRICAS)
# ════════════════════════════════════════════════════════════════════════════════

CATBOOST_META = TechniqueMetadata(
    id="catboost",
    name="CatBoost (Categorical Boosting)",
    description="Gradient boosting optimizado para datos categóricos, con manejo nativo de categorías.",
    suitable_for_input="categorical",
    suitable_for_output="numerical",
    mathematical_model="Similar a XGBoost pero con ordered target encoding nativo",
    complexity=ComplexityLevel.HIGH,
    execution_time_seconds="20-60 segundos",
    parameters={"iterations": "Boosting rounds (100)", "depth": "Profundidad árboles (6)"},
    conditions_of_use="✓ Datos categóricos\n✓ Evita target leakage automáticamente\n✓ Excelente en tabular\n✗ Lento en CPU",
    pros=["Manejo nativo de categorías", "Sin target leakage", "Excelente rendimiento"],
    cons=["Lento", "GPU recomendada", "Complejo"],
    reference="Dorogush, A. V., et al. (2018). CatBoost: gradient boosting with categorical features support",
    method_type="embedded",
    alternative_algorithms=["XGBoost", "LightGBM", "Gradient Boosting"]
)

TARGET_ENCODING_PEARSON_META = TechniqueMetadata(
    id="target_encoding_pearson",
    name="Target Encoding + Pearson",
    description="Codifica features categóricas con la media del target, luego aplica correlación de Pearson.",
    suitable_for_input="categorical",
    suitable_for_output="numerical",
    mathematical_model="Encoded = E[Y|Category], luego: ρ = Cov(X,Y) / (σₓ·σᵧ)",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="5-15 segundos",
    parameters={"encoding": "Target encoding", "threshold": "Correlación mínima (0.7)"},
    conditions_of_use="✓ Rápido\n✓ Interpretable\n✓ Datos categóricos\n✗ Riesgo de target leakage",
    pros=["Muy rápido", "Interpretable", "Correlación clara"],
    cons=["Riesgo target leakage", "Sensible a categorías raras", "Asume linealidad post-encoding"],
    reference="Target Encoding for Machine Learning - Kaggle Competition Techniques",
    method_type="filter",
    alternative_algorithms=["Kendall Correlation", "Spearman Correlation", "One-Hot Encoding + Pearson"]
)

DECISION_TREES_REGRESSOR_META = TechniqueMetadata(
    id="decision_trees_regressor",
    name="Árboles de Decisión (Regresión, Features Categóricas)",
    description="Árbol de decisión para regresión que particiona datos categóricos.",
    suitable_for_input="categorical",
    suitable_for_output="numerical",
    mathematical_model="Minimiza: Σ(yᵢ - ȳ)² en cada partición",
    complexity=ComplexityLevel.LOW,
    execution_time_seconds="5-10 segundos",
    parameters={"max_depth": "Profundidad máxima (10)", "min_samples_split": "Muestras mínimas (5)"},
    conditions_of_use="✓ Categorías categóricas\n✓ Rápido\n✓ No requiere encoding\n✗ Overfitting",
    pros=["Maneja categorías sin encoding", "Rápido", "No-lineal"],
    cons=["Overfitting", "Inestable", "Menos rendimiento que ensemble"],
    reference="Breiman, L., et al. (1984). Classification and Regression Trees",
    method_type="embedded",
    alternative_algorithms=["Random Forest", "Gradient Boosting", "CatBoost"]
)

# ════════════════════════════════════════════════════════════════════════════════
# 🏷️ CATEGÓRICA → 🏷️ CATEGÓRICA (CLASIFICACIÓN CON FEATURES CATEGÓRICAS)
# ════════════════════════════════════════════════════════════════════════════════

DECISION_TREES_CLASSIFIER_CAT_META = TechniqueMetadata(
    id="decision_trees_classifier_cat",
    name="Árboles de Decisión (Clasificación, Features Categóricas)",
    description="Árbol de decisión para clasificación con features categóricas sin necesidad de encoding.",
    suitable_for_input="categorical",
    suitable_for_output="categorical",
    mathematical_model="Gini/Entropy con splits en categorías",
    complexity=ComplexityLevel.LOW,
    execution_time_seconds="5-10 segundos",
    parameters={"max_depth": "Profundidad máxima (10)", "min_samples_split": "Muestras mínimas (5)"},
    conditions_of_use="✓ Features categóricas\n✓ Rápido\n✓ Interpretable\n✗ Overfitting",
    pros=["Nativo para categorías", "Interpretable", "Rápido"],
    cons=["Overfitting", "Inestable", "Sesgo hacia features dominantes"],
    reference="Breiman, L., et al. (1984). Classification and Regression Trees",
    method_type="embedded",
    alternative_algorithms=["Random Forest", "Gradient Boosting", "CatBoost"]
)

RELIEFF_META = TechniqueMetadata(
    id="relieff",
    name="ReliefF (Feature Relevance Estimation)",
    description="Algoritmo heurístico que estima relevancia de features basado en distancias a vecinos cercanos.",
    suitable_for_input="categorical",
    suitable_for_output="categorical",
    mathematical_model="W[A] = P(different_class_neighbor) - P(same_class_neighbor)",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="10-20 segundos",
    parameters={"n_neighbors": "Vecinos a considerar (10)", "n_features": "Features a seleccionar (20)"},
    conditions_of_use="✓ Features categóricas\n✓ Captura interacciones\n✓ Datasets pequeños-medianos\n✗ Lento en muchas features",
    pros=["Captura interacciones", "Agnóstico", "No paramétrico"],
    cons=["Lento", "Sensible a outliers", "Requiere features discretas"],
    reference="Kononenko, I. (1994). Estimating Attributes: Analysis and Extensions of RELIEF",
    method_type="filter",
    alternative_algorithms=["Chi-cuadrado", "Información Mutua", "Laplacian Score"]
)

MUTUAL_INFORMATION_CLASSIF_CAT_META = TechniqueMetadata(
    id="mutual_info_classif_cat",
    name="Mutual Information (Clasificación, Features Categóricas)",
    description="Información mutua entre features categóricas y target categórico.",
    suitable_for_input="categorical",
    suitable_for_output="categorical",
    mathematical_model="MI(X;Y) = Σ P(x,y)·log(P(x,y)/(P(x)P(y)))",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="5-15 segundos",
    parameters={"discretization": "No requerido para categorías"},
    conditions_of_use="✓ Features categóricas\n✓ Captura dependencias\n✓ Rápido\n✗ Requiere muchas muestras",
    pros=["Captura relaciones complejas", "Rápido", "Estadísticamente riguroso"],
    cons=["Requiere muchas muestras", "Sesgado hacia categorías frecuentes", "Menos estable"],
    reference="Shannon, C. E. (1948). A Mathematical Theory of Communication",
    method_type="filter",
    alternative_algorithms=["Chi-cuadrado", "ReliefF", "Laplacian Score"]
)

RANDOM_FOREST_CLASSIFIER_CAT_META = TechniqueMetadata(
    id="random_forest_classifier_cat",
    name="Random Forest (Clasificación, Features Categóricas)",
    description="Ensemble de árboles para clasificación con features categóricas.",
    suitable_for_input="categorical",
    suitable_for_output="categorical",
    mathematical_model="P(y|X) = (1/B)·Σ(Tᵦ(X)) con features categóricas",
    complexity=ComplexityLevel.MEDIUM,
    execution_time_seconds="10-30 segundos",
    parameters={"n_estimators": "Número de árboles (100)", "max_depth": "Profundidad máxima (10)"},
    conditions_of_use="✓ Features categóricas\n✓ Robusto\n✓ Multiclase\n✗ Menos interpretable",
    pros=["Robusto", "Maneja categorías", "Captura interacciones"],
    cons=["Menos interpretable", "Lento", "Sesgo hacia features dominantes"],
    reference="Breiman, L. (2001). Random Forests",
    method_type="embedded",
    alternative_algorithms=["Gradient Boosting", "CatBoost", "XGBoost"]
)

# ════════════════════════════════════════════════════════════════════════════════
# 🔧 REGISTRY: ALL 14 TECHNIQUES
# ════════════════════════════════════════════════════════════════════════════════

TECHNIQUES_REGISTRY = {
    # Numérica → Numérica (3)
    "lasso": LASSO_META,
    "rfe": RFE_META,
    "decision_trees_numeric": DECISION_TREES_NUMERIC_META,

    # Numérica → Categórica (4)
    "decision_trees_classifier": DECISION_TREES_CLASSIFIER_META,
    "random_forest_classifier": RANDOM_FOREST_CLASSIFIER_META,
    "xgboost_classifier": XGBOOST_CLASSIFIER_META,
    "mutual_info_classif": MUTUAL_INFORMATION_CLASSIF_META,

    # Categórica → Numérica (3)
    "catboost": CATBOOST_META,
    "target_encoding_pearson": TARGET_ENCODING_PEARSON_META,
    "decision_trees_regressor": DECISION_TREES_REGRESSOR_META,

    # Categórica → Categórica (4)
    "decision_trees_classifier_cat": DECISION_TREES_CLASSIFIER_CAT_META,
    "relieff": RELIEFF_META,
    "mutual_info_classif_cat": MUTUAL_INFORMATION_CLASSIF_CAT_META,
    "random_forest_classifier_cat": RANDOM_FOREST_CLASSIFIER_CAT_META,
}


def get_technique_metadata(technique_id: str) -> TechniqueMetadata:
    """Get metadata for a specific technique."""
    if technique_id not in TECHNIQUES_REGISTRY:
        raise ValueError(f"Technique '{technique_id}' not found")
    return TECHNIQUES_REGISTRY[technique_id]


def get_all_techniques_metadata() -> Dict[str, TechniqueMetadata]:
    """Get all 14 techniques metadata."""
    return TECHNIQUES_REGISTRY


def get_techniques_by_types(input_type: str, output_type: str) -> Dict[str, TechniqueMetadata]:
    """Get techniques matching input/output types."""
    return {
        k: v for k, v in TECHNIQUES_REGISTRY.items()
        if v.suitable_for_input == input_type and v.suitable_for_output == output_type
    }
