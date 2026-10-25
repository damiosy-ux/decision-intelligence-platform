"""Decision-intelligence prototype package."""

from .evidence import EvidenceSlice, validate_comparable_slices
from .evaluator import evaluate_records
from .normalizer import normalize_records

__all__ = [
    "EvidenceSlice",
    "evaluate_records",
    "normalize_records",
    "validate_comparable_slices",
]
