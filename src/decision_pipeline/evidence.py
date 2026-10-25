from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable


class EvidenceValidationError(ValueError):
    """Raised when evidence is incomplete or cannot be compared safely."""


@dataclass(frozen=True)
class EvidenceSlice:
    entity: str
    dimension: str
    context: str
    sample_size: int
    value: float


def validate_comparable_slices(
    slices: Iterable[EvidenceSlice],
    entities: tuple[str, str],
    required_dimensions: set[str],
) -> dict[str, dict[str, EvidenceSlice]]:
    """Validate complete, context-matched evidence for a two-entity comparison."""
    if len(set(entities)) != 2 or any(not entity.strip() for entity in entities):
        raise EvidenceValidationError("exactly two distinct entities are required")
    if not required_dimensions:
        raise EvidenceValidationError("at least one evidence dimension is required")

    indexed: dict[str, dict[str, EvidenceSlice]] = {entity: {} for entity in entities}
    for item in slices:
        if item.entity not in indexed or item.dimension not in required_dimensions:
            continue
        if not item.context.strip():
            raise EvidenceValidationError("evidence context must not be blank")
        if item.sample_size <= 0:
            raise EvidenceValidationError("sample size must be positive")
        if not math.isfinite(item.value) or item.value < 0:
            raise EvidenceValidationError("evidence value must be finite and non-negative")
        if item.dimension in indexed[item.entity]:
            raise EvidenceValidationError(
                f"duplicate evidence dimension: {item.entity}.{item.dimension}"
            )
        indexed[item.entity][item.dimension] = item

    for entity, dimensions in indexed.items():
        missing = required_dimensions - dimensions.keys()
        if missing:
            names = ", ".join(sorted(missing))
            raise EvidenceValidationError(f"{entity} is missing dimensions: {names}")

    first, second = entities
    for dimension in required_dimensions:
        left = indexed[first][dimension]
        right = indexed[second][dimension]
        if left.context != right.context or left.sample_size != right.sample_size:
            raise EvidenceValidationError(
                f"incomparable evidence slice for dimension: {dimension}"
            )

    return indexed
