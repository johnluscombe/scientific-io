"""Metadata, physical axes, calibration and native SIDD crop round trips."""

from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from scientific_io_nga import sicd, sidd, cphd, crsd
from scientific_io_nga.formats import family, matches_sicd, matches_sidd
from scientific_io_nga.metadata import (
    sicd_raw_metadata,
    sidd_raw_metadata,
    cphd_raw_metadata,
    crsd_raw_metadata,
)
from scientific_io_nga.sicd_calibration import Calibration
from scientific_io_nga.sidd_crop import crop_sidd
from scientific_io_nga.cphd_coordinates import sample_axis
from scientific_io_nga.cphd_vector_axes import coordinate_axis

ROOT = Path(__file__).parent / "fixtures"


class InterpretationTests(unittest.TestCase):
    def test_embedded_metadata_and_detection(self):
        sicd_path = ROOT / "sicd/synthetic-v1.3.0.sicd"
        sidd_path = ROOT / "sidd/synthetic-v3-mono8.sidd"
        for path, read in (
            (sicd_path, sicd_raw_metadata),
            (sidd_path, sidd_raw_metadata),
        ):
            raw = read(str(path))
            self.assertTrue(raw["NITF file header"])
            self.assertTrue(raw["Image headers"])
            self.assertTrue(
                any("<" in extension for extension in raw["Data extensions"])
            )
        for path, read in (
            (ROOT / "cphd/synthetic-v1.1.0.cphd", cphd_raw_metadata),
            (ROOT / "crsd/synthetic-sar-cf8.crsd", crsd_raw_metadata),
        ):
            self.assertEqual(read(str(path))["format"], "xml")
            self.assertIn("<", read(str(path))["content"])
        self.assertTrue(matches_sicd(sicd_path))
        self.assertFalse(matches_sicd(sidd_path))
        self.assertFalse(matches_sicd("file.png"))
        self.assertFalse(matches_sidd("file.png"))
        self.assertTrue(matches_sidd(sidd_path))
        with tempfile.TemporaryDirectory() as directory:
            invalid = Path(directory) / "invalid.nitf"
            invalid.write_bytes(b"NITF invalid")
            self.assertIsNone(family(invalid))
            invalid.write_bytes(b"another format")
            self.assertIsNone(family(invalid))

    def test_source_summary_records_axes_and_dimensions(self):
        reader = sicd.open_reader(ROOT / "sicd/synthetic-v1.3.0.sicd")
        try:
            metadata = reader.sicd_meta
            self.assertEqual(
                sicd.image_metadata(metadata).format_name, "SICD / NITF"
            )
            self.assertIsNone(sicd.image_axes(metadata))
        finally:
            reader.close()
        reader = sidd.open_reader(
            sidd.read_details(ROOT / "sidd/synthetic-v3-mono8.sidd")
        )
        try:
            self.assertEqual(
                sidd.sidd_metadata(reader.sidd_meta[0]).format_name,
                "SIDD / NITF",
            )
            self.assertIsNone(sidd.sidd_axes(reader.sidd_meta[0]))
        finally:
            reader.close()
        reader = crsd.CrsdReader(ROOT / "crsd/synthetic-sar-cf8.crsd")
        try:
            self.assertIn("CRSD", crsd.image_metadata(reader)["Format"])
            self.assertEqual(
                crsd.complex_metadata(reader).ImageData.NumRows,
                reader.get_data_size_as_tuple()[0][0],
            )
            self.assertIsNotNone(crsd.image_axes())
        finally:
            reader.close()
        for path in (ROOT / "cphd").glob("*.cphd"):
            reader = cphd.open_reader(path)
            try:
                self.assertEqual(reader.metadata().format_name, "CPHD")
                self.assertEqual(
                    cphd.complex_metadata(reader).ImageData.NumCols,
                    reader.size[1],
                )
                self.assertIs(reader.axes(), reader.axes())
                self.assertEqual(
                    reader.slice_axis("vertical", 0), reader.axes()["row"]
                )
                coordinates = reader.pixel_coordinates(1, 2)
                self.assertTrue(
                    all(np.isfinite(entry["value"]) for entry in coordinates)
                )
                self.assertIs(
                    reader.vector_coordinate_options(),
                    reader.vector_coordinate_options(),
                )
                with self.assertRaisesRegex(ValueError, "image index zero"):
                    reader.read(slice(None), slice(None), index=1)
            finally:
                reader.close()

    def test_axis_units_and_invalid_coordinates(self):
        self.assertIsNone(sample_axis("UNKNOWN", 1, 2, 3))
        for origin, spacing in ((np.nan, 1), (1, 0), (1, np.inf)):
            self.assertIsNone(sample_axis("FX", origin, spacing, 4))
        for domain, origin, step, unit in (
            ("FX", 1e9, 1e6, "GHz"),
            ("FX", 1e6, 1e3, "MHz"),
            ("FX", 1e3, 1, "kHz"),
            ("FX", 1, 0.1, "Hz"),
            ("TOA", 1, 0.1, "s"),
            ("TOA", 0.001, 0.0001, "ms"),
            ("TOA", 1e-6, 1e-7, "µs"),
            ("TOA", 1e-9, 1e-10, "ns"),
            ("TOA", 1e-12, 1e-13, "ns"),
        ):
            self.assertEqual(sample_axis(domain, origin, step, 3)["unit"], unit)
        self.assertIsNone(coordinate_axis("Time", "s", []))
        self.assertIsNone(coordinate_axis("Time", "s", [0, np.inf]))
        self.assertEqual(coordinate_axis("Time", "s", [2])["spacing"], 1)
        self.assertEqual(
            coordinate_axis("Time", "s", [2, 2, 3])["values"], [2, 2, 3]
        )
        with patch(
            "scientific_io_nga.cphd_vector_axes.MAX_COORDINATE_VALUES", 2
        ):
            self.assertIsNone(coordinate_axis("Time", "s", [2, 2, 3]))
        image = NS(FirstRow=0, FirstCol=0, SCPPixel=NS(Row=1, Col=2))
        for grid_type, label in (
            ("XRGYCR", "Down-range"),
            ("RGAZIM", "Down-range"),
            ("RGZERO", "Down-range"),
            ("XCTYAT", "Cross-track"),
            ("OTHER", "Row distance"),
        ):
            meta = NS(
                Grid=NS(Type=grid_type, Row=NS(SS=2), Col=NS(SS=3)),
                ImageData=image,
            )
            self.assertEqual(sicd.image_axes(meta)["row"]["label"], label)
        self.assertIsNone(sicd.image_axes(NS()))
        meta.Grid.Row.SS = 0
        self.assertIsNone(sicd.image_axes(meta))
        self.assertIsNone(sidd.sidd_axes(NS()))
        for spacing, center in ((0, 1), (1, None), (1, np.nan)):
            plane = NS(
                SampleSpacing=NS(Row=spacing),
                ReferencePoint=NS(Point=NS(Row=center)),
            )
            self.assertIsNone(
                sidd.sidd_axes(NS(Measurement=NS(PlaneProjection=plane)))
            )
        self.assertEqual(sicd.image_metadata(NS())["Format"], "SICD / NITF")
        self.assertEqual(sidd.sidd_metadata(NS())["Format"], "SIDD / NITF")
        metadata = NS(
            CollectionInfo=NS(CollectorName="Legacy"),
            Data=NS(SampleType="CI4", SignalCompressionID="ZLIB"),
        )
        self.assertEqual(cphd.cphd_metadata(metadata).signal_format, "CI4")
        self.assertEqual(cphd.cphd_metadata(metadata)["Collector"], "Legacy")

    def test_calibration_uses_source_offsets_and_masks_invalid_factors(self):
        # Known polynomial makes the physical coordinate convention observable.
        meta = NS(
            ImageData=NS(FirstRow=4, FirstCol=6, SCPPixel=NS(Row=2, Col=3)),
            Grid=NS(Row=NS(SS=2), Col=NS(SS=3)),
            Radiometric=NS(RCSSFPoly=lambda rows, columns: rows + columns),
        )
        calibration = Calibration(meta)
        self.assertEqual(calibration.options(), ["rcs", "rcs-db"])
        actual = calibration.apply(
            np.ones((2, 2)) * 2, [0, 1], [0, 2], "rcs-db"
        )
        np.testing.assert_array_equal(actual, [[26, 38], [30, 42]])
        meta.Radiometric.RCSSFPoly = lambda rows, columns: np.array(
            [[0, -1], [np.nan, 2]]
        )
        actual = calibration.apply(np.ones((2, 2)), [0, 1], [0, 1], "rcs")
        self.assertTrue(np.isnan(actual[0]).all())
        self.assertTrue(np.isnan(actual[1, 0]))
        self.assertEqual(actual[1, 1], 2)
        self.assertEqual(Calibration(NS()).options(), [])
        meta.Grid.Row.SS = 0
        self.assertEqual(calibration.options(), [])

    def test_native_sidd_crop_round_trip_preserves_samples_and_source(self):
        source = ROOT / "sidd/point-target.sidd"
        reader = sidd.open_reader(sidd.read_details(source))
        try:
            original_point = (
                reader.sidd_meta[0]
                .Measurement.PlaneProjection.ReferencePoint.Point.get_array()
                .copy()
            )
            with tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "crop.sidd"
                crop_sidd(reader, output, 1, 1, 4, 3)
                cropped = sidd.open_reader(sidd.read_details(output))
                try:
                    np.testing.assert_array_equal(
                        cropped.read(slice(None), slice(None)),
                        reader.read(slice(1, 4), slice(1, 5)),
                    )
                    np.testing.assert_array_equal(
                        cropped.sidd_meta[
                            0
                        ].Measurement.PlaneProjection.ReferencePoint.Point.get_array(),
                        original_point - [1, 1],
                    )
                finally:
                    cropped.close()
            np.testing.assert_array_equal(
                reader.sidd_meta[
                    0
                ].Measurement.PlaneProjection.ReferencePoint.Point.get_array(),
                original_point,
            )
        finally:
            reader.close()

    def test_receive_integer_channels_and_axis_validation(self):
        reader = crsd.CrsdReader(ROOT / "crsd/synthetic-rcv-ci4.crsd")
        try:
            values = reader.read(slice(0, 2), slice(0, 3))
            self.assertEqual(values.dtype.kind, "c")
            self.assertTrue(np.isfinite(values).any())
            self.assertEqual(
                reader.read(slice(0, 1), slice(0, 1), squeeze=True).ndim, 0
            )
            with self.assertRaisesRegex(ValueError, "first CRSD channel"):
                reader.read(slice(None), slice(None), index=1)
        finally:
            reader.close()
        plane = NS(
            SampleSpacing=NS(Row=2, Col=3),
            ReferencePoint=NS(Point=NS(Row=1, Col=2)),
        )
        axes = sidd.sidd_axes(NS(Measurement=NS(PlaneProjection=plane)))
        self.assertEqual(axes["column"]["origin"], -6)
        with tempfile.TemporaryDirectory() as directory:
            alias = Path(directory) / "derived.nitf"
            alias.write_bytes(
                (ROOT / "sidd/synthetic-v3-mono8.sidd").read_bytes()
            )
            self.assertFalse(matches_sicd(alias))
        with self.assertRaisesRegex(ValueError, "channel"):
            cphd.open_reader(ROOT / "cphd/synthetic-v1.1.0.cphd", 99)

    def test_binary_nitf_extensions_are_retained_and_details_closed(self):
        from unittest.mock import Mock

        for module_name, reader_function in (
            ("sarpy.io.complex.sicd.SICDDetails", sicd_raw_metadata),
            ("sarpy.io.product.sidd.SIDDDetails", sidd_raw_metadata),
        ):
            details = Mock(des_segment_sizes=[1], img_headers=[])
            details.nitf_header.to_json.return_value = {"File": "NITF"}
            details.get_des_bytes.return_value = b"\xff\xfe"
            with patch(module_name, return_value=details):
                self.assertEqual(
                    reader_function("source.nitf")["Data extensions"],
                    [b"\xff\xfe"],
                )
            details.close.assert_called_once()

    def test_sidd_crop_rejects_nonplanar_empty_and_invalid_schema_outputs(self):
        reader = sidd.open_reader(
            sidd.read_details(ROOT / "sidd/point-target.sidd")
        )
        try:
            with tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "crop.sidd"
                with patch(
                    "sarpy.io.xml.base.validate_xml_from_string",
                    return_value=False,
                ):
                    with self.assertRaisesRegex(
                        ValueError, "schema validation"
                    ):
                        crop_sidd(reader, output, 1, 1, 3, 3)
                    self.assertFalse(output.exists())
                with self.assertRaisesRegex(ValueError, "no valid SIDD"):
                    crop_sidd(reader, output, 100000, 100000, 3, 3)
                metadata = reader.sidd_meta[0]
                plane = metadata.Measurement.PlaneProjection
                metadata.Measurement.PlaneProjection = None
                with self.assertRaisesRegex(ValueError, "plane-projected"):
                    crop_sidd(reader, output, 1, 1, 3, 3)
                metadata.Measurement.PlaneProjection = plane
                metadata.Measurement.ValidData = None
                with self.assertRaisesRegex(ValueError, "schema validation"):
                    crop_sidd(reader, output, 1, 1, 3, 3)
                self.assertFalse(output.exists())
        finally:
            reader.close()

    def test_compressed_samples_without_optional_amplitude_factors(self):
        reader = cphd.open_reader(ROOT / "cphd/synthetic-compressed.cphd")
        try:
            with patch.object(
                reader.reader, "read_pvp_variable", return_value=None
            ):
                values = reader.read(slice(0, 2), slice(0, 3))
                np.testing.assert_array_equal(
                    values.real, reader._signal[:2, :3, 0]
                )
                np.testing.assert_array_equal(
                    values.imag, reader._signal[:2, :3, 1]
                )
                self.assertEqual(
                    reader.read(slice(0, 1), slice(0, 1), squeeze=True).ndim, 0
                )
        finally:
            reader.close()

    def test_crsd_rejects_compressed_and_out_of_bounds_signal_arrays(self):
        from lxml import etree

        reader = crsd.CrsdReader(ROOT / "crsd/synthetic-sar-cf8.crsd")
        try:
            root = etree.fromstring(
                b"<CRSDsar><Data><Receive><SignalCompression/></Receive></Data></CRSDsar>"
            )
            with self.assertRaisesRegex(ValueError, "Compressed CRSD"):
                reader._read_channel(root)
            with self.assertRaisesRegex(ValueError, "outside its declared"):
                reader._map_array("SIGNAL", -1, np.dtype("complex64"), (1,))
            # Missing optional fields and unmatched channel descriptions are valid summaries.
            reader.xml = etree.ElementTree(
                etree.fromstring(
                    b"<CRSDsar><Channel><Parameters><Identifier>other</Identifier></Parameters></Channel></CRSDsar>"
                )
            )
            metadata = crsd.image_metadata(reader)
            self.assertNotIn("Classification", metadata)
            self.assertNotIn("Sample rate (Hz)", metadata)
            reader.xml = etree.ElementTree(
                etree.fromstring(
                    (
                        "<CRSDsar><Channel><Parameters><Identifier>"
                        + reader.channel_id
                        + "</Identifier></Parameters></Channel></CRSDsar>"
                    ).encode()
                )
            )
            self.assertNotIn("Sample rate (Hz)", crsd.image_metadata(reader))
        finally:
            reader.close()

    def test_compressed_channel_amplitude_factors_apply_per_source_vector(self):
        reader = cphd.open_reader(ROOT / "cphd/synthetic-compressed.cphd")
        try:
            with patch.object(
                reader.reader,
                "read_pvp_variable",
                return_value=np.array([0.5, 2.0]),
            ):
                actual = reader.read(slice(0, 2), slice(0, 3))
            expected = (
                reader._signal[:2, :3, 0] + 1j * reader._signal[:2, :3, 1]
            )
            np.testing.assert_array_equal(actual[0], expected[0] * 0.5)
            np.testing.assert_array_equal(actual[1], expected[1] * 2)
        finally:
            reader.close()

    def test_unimplemented_crsd_versions_and_transmit_only_products_are_explicit(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "unsupported.crsd"
            for header in (b"CRSDtx/1.0\n", b"CRSDsar/0.3\n", b"CRSDrcv/2.0\n"):
                source.write_bytes(header)
                with self.assertRaisesRegex(
                    ValueError, "Supported CRSD inputs"
                ):
                    crsd.CrsdReader(source)
