"""Read NISAR complex and covariance source measurements without a host toolkit."""

from pathlib import Path
import runpy
import tempfile
import unittest
import numpy as np
from scientific_io_nisar import NisarReader

write = runpy.run_path(
    str(Path(__file__).parent / "fixtures/nisar/generate-nisar.py")
)["write_nisar"]


class SampleTests(unittest.TestCase):
    def test_complex_and_detected_quantities_keep_their_numerical_meaning(self):
        with tempfile.TemporaryDirectory() as directory:
            for kind in ("RSLC", "GSLC", "GCOV"):
                with self.subTest(kind=kind):
                    source = Path(directory) / f"{kind}.h5"
                    write(source, kind, width=6, height=4)
                    reader = NisarReader(source)
                    try:
                        values = reader.read(slice(0, 2), slice(0, 3))
                        self.assertEqual(
                            reader.metadata().format_name, "NISAR " + kind
                        )
                        self.assertEqual(reader.metadata().instrument, "LSAR")
                        self.assertTrue(np.isnan(values[0, 0]))
                        self.assertEqual(
                            values[1, 2], 9 if kind == "GCOV" else 9 + 18j
                        )
                    finally:
                        reader.close()


if __name__ == "__main__":
    unittest.main()
