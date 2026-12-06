"""Real TIFF, ENVI and JPEG 2000 reads, metadata, and lossless crops."""

from contextlib import nullcontext
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
from PIL.TiffImagePlugin import ImageFileDirectory_v2
import rasterio
from rasterio.transform import from_origin

from scientific_io_core.errors import SourcePixelLimitError
from scientific_io_raster import GeoTiffReader
from scientific_io_raster.envi import EnviReader, data_path
from scientific_io_raster.jpeg2000 import Jpeg2000Reader, raw_metadata
from scientific_io_raster.raster_crop import crop_tiff
from scientific_io_raster.reader import open_geotiff
from scientific_io_raster.tiff import TiffReader, tiff_decode_guard


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.values = np.arange(48, dtype=np.uint16).reshape(6, 8)

    def tearDown(self):
        self.temporary.cleanup()

    def test_tiff_modes_limits_metadata_and_decoder_guard(self):
        original = Image.MAX_IMAGE_PIXELS
        with self.assertRaisesRegex(RuntimeError, "decode"):
            with tiff_decode_guard():
                self.assertIsNone(Image.MAX_IMAGE_PIXELS)
                raise RuntimeError("decode")
        self.assertEqual(Image.MAX_IMAGE_PIXELS, original)
        for mode in (
            "1",
            "L",
            "P",
            "LA",
            "RGB",
            "RGBA",
            "CMYK",
            "I",
            "F",
            "I;16",
        ):
            with self.subTest(mode=mode):
                path = self.root / f"{mode.replace(';', '-')}.tif"
                image = Image.fromarray(self.values).convert(mode)
                tags = ImageFileDirectory_v2()
                tags[270], tags[305], tags[306] = (
                    "Sample",
                    "scientific-io",
                    "2026:01:01 00:00:00",
                )
                image.save(path, tiffinfo=tags)
                image.close()
                reader = TiffReader(path)
                try:
                    self.assertEqual(reader.get_data_size_as_tuple(), ((6, 8),))
                    actual = reader.read(slice(1, 6, 2), slice(2, 8, 2))
                    self.assertEqual(actual.shape[:2], (3, 3))
                    self.assertEqual(reader.metadata().description, "Sample")
                    if mode == "P":
                        reader.image.info["transparency"] = 0
                        self.assertEqual(
                            reader.read(slice(0, 1), slice(0, 1)).shape,
                            (1, 1, 4),
                        )
                finally:
                    reader.close()
        source = self.root / "L.tif"
        for limit in (-1, True, 1.5, "10"):
            with self.assertRaisesRegex(ValueError, "nonnegative"):
                TiffReader(source, limit)
        with self.assertRaisesRegex(ValueError, "48 pixels"):
            TiffReader(source, 10)
        png = self.root / "source.png"
        Image.new("RGB", (2, 2)).save(png)
        with self.assertRaisesRegex(ValueError, "Expected a TIFF"):
            TiffReader(png)
        reader = TiffReader(source, 0)
        try:
            with patch.object(reader.image, "crop") as crop:
                crop.return_value.__enter__.return_value.mode = "UNKNOWN"
                with self.assertRaisesRegex(ValueError, "Unsupported"):
                    reader.read(slice(None), slice(None))
        finally:
            reader.close()

    def test_tiff_crop_preserves_pixels_and_shifts_both_georeferences(self):
        source = self.root / "source.tif"
        tags = ImageFileDirectory_v2()
        tags[270] = "Source"
        tags[33922] = (0.0, 0.0, 0.0, 100.0, 200.0, 0.0)
        tags[34264] = tuple(np.diag([2.0, -3.0, 1.0, 1.0]).reshape(-1))
        Image.fromarray(self.values).save(source, tiffinfo=tags)
        reader = TiffReader(source)
        try:
            output = self.root / "crop.tif"
            crop_tiff(reader, output, 2, 1, 3, 2, tiff_decode_guard)
            with Image.open(output) as cropped:
                np.testing.assert_array_equal(
                    np.array(cropped), self.values[1:3, 2:5]
                )
                self.assertEqual(cropped.tag_v2[33922][:2], (-2.0, -1.0))
                matrix = np.array(cropped.tag_v2[34264]).reshape(4, 4)
                np.testing.assert_array_equal(matrix[:, 3], [4, -3, 0, 1])
        finally:
            reader.close()
        with GeoTiffReader(source, 0) as reader:
            crop_tiff(
                reader, self.root / "delegated.tif", 1, 1, 2, 2, nullcontext
            )
        plain = self.root / "plain.tif"
        Image.fromarray(self.values).save(plain)
        reader = TiffReader(plain)
        try:
            crop_tiff(
                reader, self.root / "plain-crop.tif", 0, 0, 2, 2, nullcontext
            )
        finally:
            reader.close()

    def test_envi_layouts_band_metadata_and_crop(self):
        for layout in ("bsq", "bil", "bip"):
            for endian in ("<", ">"):
                with self.subTest(layout=layout, endian=endian):
                    source = (
                        self.root
                        / f"{layout}{'big' if endian == '>' else 'little'}.dat"
                    )
                    values = np.stack([self.values, self.values + 100]).astype(
                        endian + "f4"
                    )
                    stored = {
                        "bsq": values,
                        "bil": values.transpose(1, 0, 2),
                        "bip": values.transpose(1, 2, 0),
                    }[layout]
                    source.write_bytes(b"X" * 32 + stored.tobytes())
                    header = source.with_suffix(".hdr")
                    header.write_text(f"""ENVI
samples = 8
lines = 6
bands = 2
header offset = 32
file type = ENVI Standard
data type = 4
interleave = {layout}
byte order = {int(endian == ">")}
band names = {{Red, Infrared}}
wavelength = {{650, 850}}
fwhm = {{10, 20}}
bbl = {{1, 0}}
wavelength units = Nanometers
sensor type = Example
map info = {{UTM, 1, 1, 500000, 4500000, 10, 20, 30, North, WGS-84, units=Meters}}
""")
                    reader = EnviReader(header, 0, 2)
                    try:
                        np.testing.assert_array_equal(
                            reader.read(
                                slice(None, None, 2), slice(None, None, 2)
                            ),
                            values[1, ::2, ::2],
                        )
                        self.assertEqual(reader.metadata()["Wavelength"], "850")
                        self.assertEqual(
                            reader.metadata()["Good band flag"], "0"
                        )
                        reader.crop(self.root / "envi-crop.tif", 2, 1, 3, 2)
                        with rasterio.open(
                            self.root / "envi-crop.tif"
                        ) as cropped:
                            np.testing.assert_array_equal(
                                cropped.read(), values[:, 1:3, 2:5]
                            )
                            self.assertEqual(cropped.transform.c, 500020)
                    finally:
                        reader.close()
                    self.assertEqual(data_path(source), source)
        header = self.root / "missing.hdr"
        header.write_text("invalid")
        with self.assertRaisesRegex(ValueError, "Expected an ENVI"):
            data_path(header)
        header.write_text("ENVI")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            data_path(header)
        header.with_suffix(".img").write_bytes(b"a")
        header.with_suffix(".dat").write_bytes(b"a")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            data_path(header)
        with patch("scientific_io_raster.envi.MAX_ENVI_HEADER_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "5 MB"):
                data_path(header)
        extensionless = self.root / "noextension"
        extensionless.write_bytes(b"x")
        extensionless.with_suffix(".hdr").write_text("ENVI")
        self.assertEqual(
            data_path(extensionless.with_suffix(".hdr")), extensionless
        )

    def test_jpeg2000_numeric_rgb_rgba_and_raw_codestream(self):
        for count in (1, 3, 4):
            source = self.root / f"bands{count}.jp2"
            dtype = "uint16" if count == 1 else "uint8"
            values = np.stack(
                [self.values + band * 20 for band in range(count)]
            ).astype(dtype)
            with rasterio.open(
                source,
                "w",
                driver="JP2OpenJPEG",
                width=8,
                height=6,
                count=count,
                dtype=dtype,
                REVERSIBLE="YES",
                QUALITY=100,
                RESOLUTIONS=1,
                **{"1BIT_ALPHA": "NO"},
            ) as target:
                target.write(values)
                if count > 1:
                    target.colorinterp = tuple(
                        [
                            rasterio.enums.ColorInterp.red,
                            rasterio.enums.ColorInterp.green,
                            rasterio.enums.ColorInterp.blue,
                        ]
                        + (
                            [rasterio.enums.ColorInterp.alpha]
                            if count == 4
                            else []
                        )
                    )
            reader = Jpeg2000Reader(source, 0)
            try:
                actual = reader.read(slice(1, 3), slice(2, 5), squeeze=True)
                expected = (
                    values[0, 1:3, 2:5]
                    if count == 1
                    else values[:, 1:3, 2:5].transpose(1, 2, 0)
                )
                np.testing.assert_array_equal(actual, expected)
                self.assertEqual(reader.metadata()["Container"], "JP2")
                self.assertEqual(len(raw_metadata(source)["bands"]), count)
                if count > 1:
                    # Invalid channel samples become transparent display pixels.
                    def masked_read(
                        instance, rows, columns, index=0, squeeze=False
                    ):
                        return np.array([[np.nan, 5.0]])

                    with patch.object(GeoTiffReader, "read", masked_read):
                        masked = reader.read(slice(0, 1), slice(0, 2))
                        self.assertEqual(masked.shape, (1, 2, 4))
                        self.assertEqual(masked[0, 0, 3], 0)
                reader.crop(self.root / "jp2-crop.tif", 1, 1, 2, 2)
            finally:
                reader.close()
            with self.assertRaisesRegex(ValueError, "band range"):
                Jpeg2000Reader(source, 0, 99)
            numeric = Jpeg2000Reader(source, 0, 2 if count > 1 else 1)
            try:
                self.assertIn("Band", numeric.metadata()["View"])
                np.testing.assert_array_equal(
                    numeric.read(slice(0, 2), slice(0, 2)), values[0, :2, :2]
                )
            finally:
                numeric.close()
        raw = self.root / "raw.j2k"
        Image.fromarray(self.values).save(raw, no_jp2=True)
        reader = Jpeg2000Reader(raw, 0)
        try:
            self.assertEqual(reader.metadata()["Container"], "Raw codestream")
        finally:
            reader.close()
        with patch("scientific_io_raster.jpeg2000.rasterio.Env") as environment:
            environment.return_value.__enter__.return_value.drivers.return_value = {}
            with self.assertRaisesRegex(ValueError, "JP2OpenJPEG"):
                Jpeg2000Reader(raw, 0)

    def test_geotiff_masks_metadata_crop_and_invalid_sources(self):
        source = self.root / "referenced.tif"
        with rasterio.open(
            source,
            "w",
            driver="GTiff",
            width=8,
            height=6,
            count=1,
            dtype="uint16",
            crs="EPSG:4326",
            transform=from_origin(-80, 40, 0.1, 0.2),
        ) as target:
            target.write(self.values, 1)
            target.set_band_description(1, "Reflectance")
            target.set_band_unit(1, "unitless")
            target.scales, target.offsets = (2,), (10,)
            target.update_tags(mission="Example")
            target.update_tags(1, sensor="Test")
            target.write_mask(
                np.where(self.values == 3, 0, 255).astype("uint8")
            )
            target.build_overviews([2], rasterio.enums.Resampling.nearest)
        reader = open_geotiff(source, 0)
        try:
            self.assertEqual(reader.get_data_size_as_tuple(), ((6, 8),))
            self.assertEqual(reader.axes()["row"]["unit"], "degree")
            self.assertEqual(reader.metadata().coordinate_system, "Geographic")
            self.assertIn("2×", reader.metadata().overviews)
            with self.assertRaisesRegex(ValueError, "positive strides"):
                reader.read(slice(None, None, -1), slice(None))
            with patch("scientific_io_raster.reader.RASTER_BLOCK_COLUMNS", 2):
                np.testing.assert_array_equal(
                    reader.read(slice(1, 3), slice(0, 8, 5)),
                    self.values[1:3, ::5],
                )
            reader.crop(self.root / "geo-crop.tif", 1, 0, 4, 3)
            with rasterio.open(self.root / "geo-crop.tif") as target:
                np.testing.assert_array_equal(
                    target.read(1), self.values[:3, 1:5]
                )
                self.assertEqual(target.tags()["mission"], "Example")
                self.assertEqual(target.descriptions, ("Reflectance",))
                self.assertEqual(target.scales, (2.0,))
                self.assertEqual(target.dataset_mask()[0, 2], 0)
        finally:
            reader.close()
        with self.assertRaises(SourcePixelLimitError):
            GeoTiffReader(source, 1)
        plain = self.root / "plain.tif"
        Image.fromarray(self.values).save(plain)
        self.assertIsNone(open_geotiff(plain, 0))
        self.assertIsNone(open_geotiff(self.root / "missing.tif", 0))
        for dtype in ("complex64", "uint64", "int64"):
            path = self.root / (dtype + ".tif")
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                width=2,
                height=2,
                count=1,
                dtype=dtype,
            ) as output:
                output.write(np.ones((1, 2, 2), dtype=dtype))
            with self.assertRaises(ValueError):
                GeoTiffReader(path, 0)

    def test_palette_crop_and_unsupported_georeferencing(self):
        from types import SimpleNamespace
        from rasterio.transform import Affine

        source = self.root / "palette.tif"
        with rasterio.open(
            source,
            "w",
            driver="GTiff",
            width=8,
            height=6,
            count=1,
            dtype="uint8",
            crs="EPSG:4326",
            transform=from_origin(0, 10, 1, 1),
        ) as target:
            target.write(self.values.astype("uint8"), 1)
            target.write_colormap(1, {0: (0, 0, 0, 255), 1: (255, 0, 0, 255)})
        with GeoTiffReader(source, 0) as reader:
            reader.crop(self.root / "palette-crop.tif", 0, 0, 2, 2)
            with rasterio.open(self.root / "palette-crop.tif") as cropped:
                self.assertEqual(cropped.colormap(1)[1], (255, 0, 0, 255))
        with patch("scientific_io_raster.reader.MAX_RASTER_BANDS", 0):
            with self.assertRaisesRegex(ValueError, "band count"):
                GeoTiffReader(source, 0)
        for reader_type in (GeoTiffReader, EnviReader):
            reader = object.__new__(reader_type)
            reader.dataset = SimpleNamespace(
                gcps=([], None), tags=lambda ns: {"LINE_OFF": "0"}
            )
            with self.assertRaisesRegex(ValueError, "GCP/RPC"):
                reader.crop(self.root / "unsupported.tif", 0, 0, 2, 2)
        for crs, transform in (
            ("EPSG:4978", from_origin(0, 10, 1, 1)),
            ("EPSG:4326", Affine(0, 0, 2, 0, -1, 10)),
        ):
            with rasterio.open(
                source,
                "w",
                driver="GTiff",
                width=8,
                height=6,
                count=1,
                dtype="uint8",
                crs=crs,
                transform=transform,
            ) as target:
                target.write(self.values.astype("uint8"), 1)
            with GeoTiffReader(source, 0) as reader:
                self.assertIsNone(reader.axes())
                self.assertIn("Coordinate notice", reader.metadata())

    def test_nonfinite_affine_metadata_does_not_advertise_physical_axes(self):
        from types import SimpleNamespace

        reader = object.__new__(GeoTiffReader)
        reader.dataset = SimpleNamespace(
            crs=rasterio.crs.CRS.from_epsg(4326),
            transform=rasterio.Affine(1, 0, float("inf"), 0, -1, 0),
            gcps=([], None),
            tags=lambda ns: {},
        )
        self.assertIsNone(reader.axes())

    def test_sparse_envi_metadata_does_not_invent_spectral_values(self):
        source = self.root / "simple.dat"
        with rasterio.open(
            source,
            "w",
            driver="ENVI",
            width=8,
            height=6,
            count=1,
            dtype="uint16",
        ) as output:
            output.write(self.values, 1)
        with EnviReader(source, 0) as reader:
            self.assertNotIn("Wavelength", reader.metadata())
            reader.crop(self.root / "simple-crop.tif", 0, 0, 2, 2)
        header = source.with_suffix(".hdr")
        header.write_text(header.read_text() + "\nwavelength = {1, 2}\n")
        with EnviReader(source, 0) as reader:
            self.assertNotIn("Wavelength", reader.metadata())
