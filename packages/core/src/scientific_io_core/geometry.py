"""Generic source-coordinate geometry used when writing image chips."""

from __future__ import annotations
import numpy as np
from .types import Samples, FloatArray


def clip_polygon(
    points: Samples, left: int, top: int, right: int, bottom: int
) -> FloatArray:
    """Clip row/column vertices to an inclusive rectangular source-coordinate boundary.

    Args:
        points: Coordinates to transform or clip.
        left: Inclusive left source-pixel edge.
        top: Inclusive top source-pixel edge.
        right: Exclusive right source-pixel edge.
        bottom: Exclusive bottom source-pixel edge.
    """

    result = [np.asarray(point, dtype=float) for point in points]

    for axis, boundary, is_lower_boundary in (
        (0, top, True),
        (0, bottom, False),
        (1, left, True),
        (1, right, False),
    ):
        previous, previous_vertices = result[-1] if result else None, result
        result = []

        for current in previous_vertices:
            is_inside = (
                current[axis] >= boundary
                if is_lower_boundary
                else current[axis] <= boundary
            )
            previous_inside = (
                previous[axis] >= boundary
                if is_lower_boundary
                else previous[axis] <= boundary
            )

            if is_inside != previous_inside:
                intersection_fraction = (boundary - previous[axis]) / (
                    current[axis] - previous[axis]
                )
                result.append(
                    previous + intersection_fraction * (current - previous)
                )

            if is_inside:
                result.append(current)

            previous = current

    return np.asarray(result)
