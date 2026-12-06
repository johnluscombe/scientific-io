"""Read all UAVSAR scattering and covariance terms and validate annotation variants."""

from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

from scientific_io_nasa_airborne import UavsarReader
from scientific_io_nasa_airborne.uavsar import (
    annotation,
    complex_metadata,
    product_path,
)

write = runpy.run_path(
    str(Path(__file__).parent / "fixtures/uavsar/generate-uavsar.py")
)["write_uavsar"]


class LayerTests(unittest.TestCase):
    def test_every_layer_has_correct_sample_kind_and_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            source = write(directory, width=6, height=4)
            initial = UavsarReader(source)
            count = len(initial.products)
            initial.close()
            self.assertEqual(count, 16)
            for selection in range(1, count + 1):
                reader = UavsarReader(source, selection=selection)
                try:
                    self.assertEqual(reader.get_data_size_as_tuple(), ((4, 6),))
                    self.assertEqual(
                        complex_metadata(reader).ImageData.NumRows, 4
                    )
                    self.assertEqual(
                        reader.sample_kind,
                        "complex" if reader.complex else "detected",
                    )
                    self.assertEqual(
                        reader.metadata().format_name,
                        "UAVSAR " + reader.product["kind"].upper(),
                    )
                    self.assertEqual(
                        reader.axes()["column"]["unit"],
                        "degree" if reader.product["kind"] == "grd" else "m",
                    )
                    self.assertTrue(
                        np.isfinite(reader.read(slice(1, 2), slice(0, 2))).all()
                    )
                    with self.assertRaisesRegex(ValueError, "positive strides"):
                        reader.read(slice(None, None, -1), slice(None))
                finally:
                    reader.close()
            for invalid in (0, True, count + 1):
                with self.assertRaisesRegex(ValueError, "selection"):
                    UavsarReader(source, invalid)

    def test_annotation_encoding_and_missing_files_fail_early(self):
        with tempfile.TemporaryDirectory() as directory:
            source = write(directory, width=4, height=3)
            original = source.read_text()
            for field, value, message in (
                ("slc_mag.val_size", "4", "sample size"),
                ("slc_mag.val_frmt", "UNSUPPORTED", "encoding"),
                ("slc_mag.val_endi", "BIG ENDIAN", "little-endian"),
                ("slc_mag.set_rows", "nan", "integer"),
                ("slc_mag.set_cols", "2.5", "integer"),
                ("slc_mag.set_rows", "0", "dimensions"),
            ):
                # Replace a key irrespective of the annotation's optional unit suffix.
                lines = [
                    line
                    for line in original.splitlines()
                    if not line.lower().startswith(field + " ")
                ]
                source.write_text("\n".join(lines + [field + " = " + value]))
                with (
                    self.subTest(field=field, value=value),
                    self.assertRaisesRegex(ValueError, message),
                ):
                    UavsarReader(source)
            source.write_text(original.replace("slc_mag.", "slc_amp."))
            reader = UavsarReader(source)
            try:
                self.assertEqual(reader.prefix, "slc_amp")
            finally:
                reader.close()
            source.write_text("bad(key)(units) = value")
            with self.assertRaisesRegex(ValueError, "Malformed"):
                annotation(source)
            with self.assertRaisesRegex(ValueError, "local relative"):
                product_path(source.parent, "/absolute.slc")

    def test_reference_escape_duplicates_missing_arrays_and_bad_coordinates(
        self,
    ):
        from scientific_io_nasa_airborne.uavsar import find_annotation, products

        with tempfile.TemporaryDirectory() as directory:
            source = write(directory, width=4, height=3)
            original = source.read_text()
            with self.assertRaisesRegex(ValueError, "escapes"):
                product_path(source.parent, "../outside.slc")
            source.write_text("Site = First\nSite = Second\n")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                annotation(source)
            source.write_text(original)
            with self.assertRaisesRegex(ValueError, "exactly one"):
                find_annotation(source.parent / "unknown.slc")
            self.assertEqual(
                products(source, {"slchh": "not-downloaded.slc"}), []
            )
            file = source.parent / "synthetic_HH.slc"
            file.write_bytes(b"incomplete")
            with self.assertRaisesRegex(ValueError, "binary size"):
                UavsarReader(source)
            source = write(directory, width=4, height=3)
            reader = UavsarReader(source)
            try:
                reader.units["slc_mag.row_mult"] = "unknown"
                self.assertIsNone(reader.axes())
                reader.fields["slc_mag.row_mult"] = "nan"
                self.assertIsNone(reader.axes())
            finally:
                reader.close()
