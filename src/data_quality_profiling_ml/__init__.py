"""Automated Data Quality (DQ) profiling, DQ rule validation, and wine quality Machine Learning (ML)."""

from .generator import generate_customer_records, generate_wine_quality
from .ml import train_wine_quality_models
from .profiling import profile_dataset
from .rules import default_customer_rules, quality_scores, run_rules
from .schemas import DqRule, RuleType, Severity

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "DqRule",
    "RuleType",
    "Severity",
    "default_customer_rules",
    "generate_customer_records",
    "generate_wine_quality",
    "profile_dataset",
    "quality_scores",
    "run_rules",
    "train_wine_quality_models",
]
