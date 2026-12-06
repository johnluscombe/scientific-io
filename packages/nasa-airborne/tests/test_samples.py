"""Read known UAVSAR scattering samples independently of an image application."""

from pathlib import Path
import runpy
import tempfile
import unittest
import numpy as np
from scientific_io_nasa_airborne import UavsarReader

write = runpy.run_path(
    str(Path(__file__).parent / "fixtures/uavsar/generate-uavsar.py")
)["write_uavsar"]


class SampleTests(unittest.TestCase):
    def test_complex_samples_and_source_distances(self):
        with tempfile.TemporaryDirectory() as directory:
            source = write(directory, width=8, height=4)
            reader = UavsarReader(source)
            try:
                samples = reader.read(slice(0, 2), slice(0, 3))
                self.assertTrue(np.isnan(samples[0, 0]))
                self.assertEqual(samples[1, 2], 3 + 3j)
                self.assertEqual(reader.axes()["column"]["unit"], "m")
                self.assertEqual(reader.metadata().annotation, source.name)
            finally:
                reader.close()


if __name__ == "__main__":
    unittest.main()
