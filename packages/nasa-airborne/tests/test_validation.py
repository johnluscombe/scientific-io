"""Bounded UAVSAR annotation parsing, layouts, and coordinate fallbacks."""

from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch
from scientific_io_nasa_airborne import uavsar

write = runpy.run_path(
    str(Path(__file__).parent / "fixtures/uavsar/generate-uavsar.py")
)["write_uavsar"]


class ValidationTests(unittest.TestCase):
    def test_annotations_and_references_are_bounded_and_local(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "bad.ann"
            source.write_text("bad(key(value) = 1\n")
            with self.assertRaisesRegex(ValueError, "Malformed"):
                uavsar.annotation(source)
            source.write_bytes(b" " * (5 * 1024 * 1024 + 1))
            with self.assertRaisesRegex(ValueError, "exceeds 5 MB"):
                uavsar.annotation(source)
            for value in [
                "",
                "/absolute.slc",
                "C:\\scene.slc",
                "https://host/data.slc",
            ]:
                with self.assertRaisesRegex(ValueError, "local relative"):
                    uavsar.product_path(root, value)
            self.assertEqual(uavsar.products(source, {}), [])
            with self.assertRaisesRegex(ValueError, "extension"):
                uavsar.products(source, {"slchh": "wrong.tif"})
            with patch.object(uavsar, "UAVSAR_MAX_ANNOTATION_CANDIDATES", 1):
                (root / "second.ann").write_text("")
                with self.assertRaisesRegex(ValueError, "Too many"):
                    uavsar.find_annotation(root / "unknown.slc")
            source.write_text("Site Description = no products\n")
            with self.assertRaisesRegex(ValueError, "no downloaded"):
                uavsar.UavsarReader(source)

    def test_layout_limits_encodings_and_headers_fail_before_mapping_samples(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            source = write(Path(directory), width=4, height=3)
            original = source.read_text()
            (Path(directory) / "unrelated.ann").write_text(
                "Site Description = different collection\n"
            )
            self.assertEqual(
                uavsar.find_annotation(
                    next(Path(directory).glob("*.slc")).resolve()
                )[0],
                source.resolve(),
            )
            for extra, message in [
                ("slc_mag.val_frmt = PACKED\n", "encoding"),
                ("", "maxTiffPixels"),
            ]:
                source.write_text(original + extra)
                with self.assertRaisesRegex(ValueError, message):
                    uavsar.UavsarReader(
                        source, max_pixels=1 if not extra else 0
                    )
            source.write_text(
                original.replace(
                    "set_hddr (bytes) = 0", "set_hddr (bytes) = 16"
                )
            )
            with self.assertRaisesRegex(ValueError, "header/trailer"):
                uavsar.UavsarReader(source)
            source.write_text(original.replace("slc_mag.", "slc_amp."))
            reader = uavsar.UavsarReader(source)
            try:
                self.assertEqual(reader.prefix, "slc_amp")
                for rows, columns in [
                    (slice(None, None, -1), slice(None)),
                    (slice(None), slice(None, None, -1)),
                ]:
                    with self.assertRaisesRegex(ValueError, "positive strides"):
                        reader.read(rows, columns)
                self.assertEqual(
                    uavsar.complex_metadata(reader).ImageData.NumCols, 4
                )
                reader.fields["slc_amp.set_proj"] = "UNKNOWN"
                self.assertIsNone(reader.axes())
                reader.fields["slc_amp.set_proj"] = "SCX"
                del reader.fields["slc_amp.row_addr"]
                self.assertIsNone(reader.axes())
            finally:
                reader.close()


if __name__ == "__main__":
    unittest.main()
