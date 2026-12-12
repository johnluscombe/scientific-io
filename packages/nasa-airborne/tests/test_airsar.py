"""Verify source quantities, independent decoder expectations, and bad layouts."""

from pathlib import Path
import runpy
import tempfile
import unittest
from scientific_io_nasa_airborne import AirsarReader
from scientific_io_nasa_airborne.airsar import is_airsar

write = runpy.run_path(
    str(Path(__file__).parent / "fixtures/airsar/generate-airsar.py")
)["write_airsar"]


class AirsarTests(unittest.TestCase):
    def test_polarimetry_and_stokes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory)
            # Independent scalar expectations for the first compressed pixel.
            m11 = 1.5
            m33, m44 = 25 * m11 / 127, 35 * m11 / 127
            m22 = m11 - m33 - m44
            expected = [
                m11 + m22 + 40 * m11 / 127,
                m11 - m22,
                m11 + m22 - 40 * m11 / 127,
                m11,
                20 * m11 / 127,
                -900 * m11 / 127**2,
                1600 * m11 / 127**2,
                m22,
                -2500 * m11 / 127**2,
                3600 * m11 / 127**2,
                m33,
                -15 * m11 / 127,
                m44,
            ]
            for selection, value in enumerate(expected, 1):
                reader = AirsarReader(path, selection)
                try:
                    samples = reader.read(slice(0, 5, 2), slice(0, 8, 3))
                    self.assertEqual(samples.shape, (3, 3))
                    self.assertAlmostEqual(samples[0, 0], value)
                    self.assertEqual(
                        reader.metadata().format_name, "AIRSAR POLSAR"
                    )
                    self.assertEqual(
                        reader.axes()["column"]["label"], "Slant range"
                    )
                    self.assertEqual(
                        len(reader.raw_metadata()["Parameter header"]), 100
                    )
                finally:
                    reader.close()

    def test_invalid_headers_and_unsupported_encodings(self):
        with tempfile.TemporaryDirectory() as directory:
            for field, value in (
                (1, 1),
                (3, -1),
                (3, 1.5),
                (13, 0),
                (14, 7900),
                (15, "AZIMUTH"),
                (7, "SCATTERING MATRIX COMPRESSED"),
                (8, "UNKNOWN"),
            ):
                with self.subTest(field=field, value=value):
                    path = write(directory)
                    with path.open("r+b") as source:
                        source.seek((field - 1) * 50)
                        source.write(
                            ("TEST = " + str(value).rjust(43)).encode("ascii")
                        )
                    with self.assertRaises(ValueError):
                        AirsarReader(path)

            path = write(directory, "elevation")
            with path.open("r+b") as source:
                source.seek(16 * 50)
                source.write(("TEST = " + "0".rjust(43)).encode("ascii"))
            with self.assertRaisesRegex(ValueError, "DEM header"):
                AirsarReader(path)

    def test_signed_exponent_and_mantissa(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory)
            with path.open("r+b") as source:
                source.seek(8000)
                source.write(
                    bytes((254, 192))
                )  # Signed exponent -2, mantissa -64.
            reader = AirsarReader(path, 4)
            try:
                self.assertAlmostEqual(
                    reader.read(slice(0, 1), slice(0, 1))[0, 0],
                    (1.5 - 64 / 254) * 0.25,
                )
            finally:
                reader.close()

    def test_topsar_quantities_and_big_endian_signed_dem(self):
        with tempfile.TemporaryDirectory() as directory:
            for kind, value in (
                ("elevation", 90),
                ("VV", 0),
                ("incidence", 0),
                ("correlation", 0),
                ("topsar", None),
            ):
                reader = AirsarReader(write(directory, kind))
                try:
                    self.assertEqual(
                        reader.metadata().format_name, "AIRSAR TOPSAR"
                    )
                    self.assertEqual(
                        reader.axes()["column"]["label"], "Ground range"
                    )
                    sample = reader.read(slice(0, 1), slice(0, 2))
                    if value is not None:
                        self.assertEqual(sample[0, 0], value)
                    if kind == "elevation":
                        self.assertEqual(sample[0, 1], 90.5)
                    if kind == "incidence":
                        self.assertAlmostEqual(sample[0, 1], 180 / 255)
                    if kind == "correlation":
                        self.assertAlmostEqual(sample[0, 1], 1 / 255)
                finally:
                    reader.close()

    def test_rejects_invalid_layout_selection_and_unrelated_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory)
            self.assertTrue(is_airsar(path))
            for selection in (0, 14, True):
                with self.assertRaises(ValueError):
                    AirsarReader(path, selection)
            with self.assertRaises(ValueError):
                AirsarReader(path, max_pixels=2)
            reader = AirsarReader(path)
            try:
                with self.assertRaises(ValueError):
                    reader.read(slice(None, None, -1), slice(None))
            finally:
                reader.close()
            path.write_bytes(path.read_bytes()[:8100])
            with self.assertRaisesRegex(ValueError, "Truncated"):
                AirsarReader(path)
            path.write_bytes(b"unrelated raw binary")
            self.assertFalse(is_airsar(path))
            with self.assertRaisesRegex(ValueError, "Not an integrated"):
                AirsarReader(path)


if __name__ == "__main__":
    unittest.main()
