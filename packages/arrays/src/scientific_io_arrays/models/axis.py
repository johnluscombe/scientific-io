"""Declared source models for axis data."""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class AxisConfiguration:
    """Describe regular coordinates or the name of an explicit coordinate array."""

    label: str
    """Human-readable dimension label."""

    unit: str = "pixel"
    """Coordinate unit declared by the caller."""

    origin: float = 0
    """Coordinate of the first source sample."""

    spacing: float = 1
    """Signed increment between adjacent samples."""

    coordinates: str = ""
    """Optional source dataset containing explicit coordinate values."""

    def __post_init__(self) -> None:
        """Validate coordinate descriptions before opening coordinate arrays."""
        if (
            not isinstance(self.label, str)
            or not self.label.strip()
            or len(self.label) > 100
        ):
            raise ValueError("Axis labels must contain 1–100 characters")
        if self.unit not in ("pixel", "m", "s", "Hz", "degree"):
            raise ValueError("Unsupported coordinate unit")
        if (
            not all(
                type(value) in (int, float) and math.isfinite(value)
                for value in (self.origin, self.spacing)
            )
            or self.spacing == 0
        ):
            raise ValueError(
                "Coordinate origins and nonzero spacings must be finite"
            )
        if not isinstance(self.coordinates, str):
            raise ValueError("Coordinate dataset names must be strings")
