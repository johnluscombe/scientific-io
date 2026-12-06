"""Dataset descriptions support non-image scientific arrays."""

import unittest
from dataclasses import FrozenInstanceError

from scientific_io_core import DatasetDescriptor


class DescriptorTests(unittest.TestCase):
    def test_higher_dimensional_description_is_immutable(self):
        descriptor = DatasetDescriptor(
            "temperature",
            "Temperature",
            (4, 10, 20),
            "float32",
            ("time", "y", "x"),
            "K",
        )
        self.assertEqual(descriptor.unit, "K")
        with self.assertRaises(FrozenInstanceError):
            descriptor.shape = (1,)


if __name__ == "__main__":
    unittest.main()
