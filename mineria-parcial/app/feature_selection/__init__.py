"""Feature Selection Package - 14 advanced feature selection techniques."""

from .engine import FeatureSelectionEngine
from .techniques_implementation import execute_technique, execute_technique_with_raw_scores, TECHNIQUE_CLASSES
from .utils import prepare_data, encode_categorical
from .normalized_response import NormalizedFeatureSelectionResponse, InputType, TargetType, TaskType, SelectionType, ScoreType
from .validator import validate_technique_compatibility, infer_input_type, infer_target_type
from .adapters import (
    TechniqueAdapter, LassoAdapter, RFEAdapter, PearsonAdapter,
    ImportanceAdapter, XGBoostAdapter, ReliefFAdapter,
)

__all__ = [
    'FeatureSelectionEngine',
    'execute_technique',
    'execute_technique_with_raw_scores',
    'TECHNIQUE_CLASSES',
    'prepare_data',
    'encode_categorical',
    'NormalizedFeatureSelectionResponse',
    'InputType',
    'TargetType',
    'TaskType',
    'SelectionType',
    'ScoreType',
    'validate_technique_compatibility',
    'infer_input_type',
    'infer_target_type',
    'TechniqueAdapter',
    'LassoAdapter',
    'RFEAdapter',
    'PearsonAdapter',
    'ImportanceAdapter',
    'XGBoostAdapter',
    'ReliefFAdapter',
]

__version__ = '2.0.0'
