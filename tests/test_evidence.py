import pytest

from decision_pipeline.evidence import EvidenceSlice
from decision_pipeline.evidence import EvidenceValidationError
from decision_pipeline.evidence import validate_comparable_slices


def sample_slices():
    return [
        EvidenceSlice("Example Alpha", "offensive", "matched_context", 6, 4.0),
        EvidenceSlice("Example Alpha", "defensive", "matched_context", 6, 3.0),
        EvidenceSlice("Example Beta", "offensive", "matched_context", 6, 5.0),
        EvidenceSlice("Example Beta", "defensive", "matched_context", 6, 2.0),
    ]


def test_validator_accepts_complete_comparable_dimensions():
    indexed = validate_comparable_slices(
        sample_slices(),
        ("Example Alpha", "Example Beta"),
        {"offensive", "defensive"},
    )

    assert indexed["Example Alpha"]["defensive"].sample_size == 6
    assert indexed["Example Beta"]["offensive"].context == "matched_context"


def test_validator_rejects_missing_required_dimension():
    slices = [item for item in sample_slices() if not (
        item.entity == "Example Beta" and item.dimension == "defensive"
    )]

    with pytest.raises(EvidenceValidationError, match="missing dimensions: defensive"):
        validate_comparable_slices(
            slices,
            ("Example Alpha", "Example Beta"),
            {"offensive", "defensive"},
        )


def test_validator_rejects_mismatched_context_or_sample_window():
    slices = sample_slices()
    slices[-1] = EvidenceSlice(
        "Example Beta", "defensive", "different_context", 3, 2.0
    )

    with pytest.raises(EvidenceValidationError, match="incomparable evidence slice"):
        validate_comparable_slices(
            slices,
            ("Example Alpha", "Example Beta"),
            {"offensive", "defensive"},
        )
