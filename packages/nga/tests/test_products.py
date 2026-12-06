"""Open actual synthetic NGA containers without any Nova toolkit on sys.path."""

from pathlib import Path
import unittest
import numpy as np

from scientific_io_nga import family, sicd, sidd, cphd, crsd

ROOT = Path(__file__).parent / "fixtures"


class ProductTests(unittest.TestCase):
    def test_nitf_products_and_phase_histories_have_bounded_source_reads(self):
        products = [
            (ROOT / "sicd/synthetic-v1.3.0.sicd", "sicd"),
            (ROOT / "sidd/synthetic-v3-mono8.sidd", "sidd"),
            (ROOT / "crsd/synthetic-sar-cf8.crsd", "crsd"),
            *((file, "cphd") for file in (ROOT / "cphd").glob("*.cphd")),
        ]
        for source, kind in products:
            with self.subTest(source=source.name):
                before = source.read_bytes()
                self.assertEqual(family(source), kind)
                if kind == "sicd":
                    reader = sicd.open_reader(source)
                elif kind == "sidd":
                    reader = sidd.open_reader(sidd.read_details(source))
                elif kind == "crsd":
                    reader = crsd.CrsdReader(source)
                else:
                    reader = cphd.open_reader(source)
                try:
                    rows, columns = reader.get_data_size_as_tuple()[0][:2]
                    self.assertGreater(rows, 1)
                    self.assertGreater(columns, 1)
                    samples = reader.read(slice(0, 2), slice(0, 2))
                    self.assertEqual(samples.shape[:2], (2, 2))
                    self.assertTrue(np.isfinite(samples).any())
                finally:
                    reader.close()
                self.assertEqual(before, source.read_bytes())


if __name__ == "__main__":
    unittest.main()
