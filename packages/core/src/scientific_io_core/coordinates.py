"""Validation shared by physical coordinate interpretations."""

import math


def valid_spacing(value: object) -> bool:
    """Return whether a scalar sample spacing is finite and positive.

    Args:
        value: Candidate source sample spacing.

    Returns:
        True only for finite positive numerical spacings.
    """
    return (
        isinstance(value, (int, float)) and math.isfinite(value) and value > 0
    )
