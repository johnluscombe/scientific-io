"""Read Capella products without any Nova toolkit, provider, or GUI installed."""

import json
import runpy
import tempfile
import unittest
from pathlib import Path

import numpy as np
import rasterio
from scientific_io_capella import open_tiff, probe_tiff, raw_metadata

fixtures = runpy.run_path(
    str(Path(__file__).parent / "fixtures/generate_capella.py")
)


class ReaderTests(unittest.TestCase):
    def test_complex_measurement_descriptor_and_strided_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            source = fixtures["write_capella"](
                Path(directory) / "slc.tif", width=8, height=5
            )
            before = source.read_bytes()
            self.assertTrue(probe_tiff(source))
            with open_tiff(source, 0) as reader:
                self.assertEqual(reader.get_data_size_as_tuple(), ((5, 8),))
                (descriptor,) = reader.datasets()
                self.assertEqual(descriptor.shape, (5, 8))
                self.assertEqual(descriptor.dtype, "complex64")
                self.assertEqual(descriptor.dimensions, ("row", "column"))
                selection = (slice(1, 5, 2), slice(2, 8, 3))
                values = reader.read_dataset(descriptor.id, selection)
                np.testing.assert_array_equal(
                    values, [[3 + 3j, 6 + 3j], [3 + 5j, 6 + 5j]]
                )
                self.assertEqual(reader.metadata().format_name, "Capella SLC")
                self.assertEqual(reader.axes()["row"]["spacing"], 0.5)
                self.assertEqual(reader.axes()["column"]["spacing"], 0.75)
                self.assertEqual(
                    reader.read_dataset(
                        "measurement", (slice(0, 0), slice(None))
                    ).shape,
                    (0, 8),
                )
                with self.assertRaises(KeyError):
                    reader.read_dataset("missing", selection)
                with self.assertRaises(ValueError):
                    reader.read_dataset("measurement", (slice(None),))
                with self.assertRaises(ValueError):
                    reader.read_dataset(
                        "measurement", (slice(None, None, -1), slice(None))
                    )
                dataset = reader.dataset
            self.assertTrue(dataset.closed)
            self.assertEqual(source.read_bytes(), before)

    def test_detected_products_keep_stored_values_masks_and_georeferencing(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            for kind in ("GEC", "GEO"):
                with self.subTest(kind=kind):
                    source = fixtures["write_detected"](
                        Path(directory) / f"{kind}.tif",
                        kind=kind,
                        width=8,
                        height=5,
                    )
                    with open_tiff(source, 0) as reader:
                        self.assertEqual(
                            reader.get_data_size_as_tuple(), ((5, 8),)
                        )
                        self.assertEqual(reader.datasets()[0].dtype, "uint16")
                        values = reader.read_dataset(
                            "measurement", (slice(0, 2), slice(0, 3))
                        )
                        self.assertTrue(np.isnan(values[0, 0]))
                        self.assertEqual(values[1, 2], 103)
                        self.assertEqual(
                            reader.metadata()["Product type"], kind
                        )
                        self.assertIsNotNone(reader.axes())
                        dataset = reader.raster.dataset
                    self.assertTrue(dataset.closed)

    def test_raw_metadata_and_source_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            source = fixtures["write_capella"](
                Path(directory) / "slc.tif", width=8, height=5
            )
            metadata = raw_metadata(source)
            original = json.loads(
                metadata["tags"]["default"]["TIFFTAG_IMAGEDESCRIPTION"]
            )
            self.assertEqual(original["product_type"], "SLC")
            self.assertEqual(metadata["profile"]["dtype"], "complex64")
            with self.assertRaisesRegex(ValueError, "pixel limit"):
                open_tiff(source, 1)
            with rasterio.open(source, "r+") as dataset:
                dataset.update_tags(TIFFTAG_IMAGEDESCRIPTION="[]")
            self.assertFalse(probe_tiff(source))


if __name__ == "__main__":
    unittest.main()
