"""Bounded generic raster reads retain original values and coordinate semantics."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from scientific_io_raster import GeoTiffReader


class RasterTests(unittest.TestCase):
    def test_selected_band_strides_masks_and_pixel_center_axes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bands.tif"
            with rasterio.open(
                source,
                "w",
                driver="GTiff",
                width=6,
                height=4,
                count=2,
                dtype="float32",
                nodata=-999,
                crs="EPSG:32618",
                transform=from_origin(100, 200, 2, 3),
            ) as dataset:
                values = np.arange(24, dtype="float32").reshape(4, 6)
                values[0, 0] = -999
                dataset.write(values, 1)
                dataset.write(values * 2, 2)
            with GeoTiffReader(source, 0) as reader:
                result = reader.read_dataset(
                    "measurement", (slice(None, None, 2), slice(None, None, 2))
                )
                self.assertTrue(np.isnan(result[0, 0]))
                np.testing.assert_array_equal(result[1], [12, 14, 16])
                self.assertEqual(reader.axes()["column"]["origin"], 101)
                self.assertEqual(reader.axes()["row"]["origin"], 198.5)
                with self.assertRaisesRegex(ValueError, "index zero"):
                    reader.read(slice(None), slice(None), index=1)
            with GeoTiffReader(source, 0, band=2) as reader:
                self.assertEqual(
                    reader.read_dataset(
                        "measurement", (slice(1, 2), slice(1, 2))
                    )[0, 0],
                    14,
                )
            for band in (0, 3, True):
                with self.assertRaisesRegex(ValueError, "band"):
                    GeoTiffReader(source, 0, band=band)


if __name__ == "__main__":
    unittest.main()
