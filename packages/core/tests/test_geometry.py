"""Verify clipping intersections and protocol enum formatting."""

import unittest
import numpy as np

from scientific_io_core.geometry import clip_polygon
from scientific_io_core.quantities import ReaderType, ScalingMode


class GeometryTests(unittest.TestCase):
    def test_polygon_is_clipped_to_each_edge_without_changing_inside_vertices(
        self,
    ):
        enclosing = np.array([[-2, -2], [-2, 8], [8, 8], [8, -2]])
        actual = clip_polygon(enclosing, 0, 1, 5, 6)
        self.assertEqual(
            {tuple(point) for point in actual}, {(1, 0), (1, 5), (6, 5), (6, 0)}
        )
        inside = np.array([[2, 1], [2, 3], [4, 3]])
        np.testing.assert_array_equal(clip_polygon(inside, 0, 1, 5, 6), inside)
        self.assertEqual(clip_polygon(inside, 10, 10, 20, 20).size, 0)
        self.assertEqual(clip_polygon([], 0, 0, 1, 1).size, 0)

    def test_enum_values_round_trip_as_wire_strings(self):
        self.assertEqual(str(ReaderType.CPHD), "CPHD")
        for mode in ScalingMode:
            self.assertEqual(ScalingMode(str(mode)), mode)
