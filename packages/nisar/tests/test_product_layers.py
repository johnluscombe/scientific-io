"""All supported NISAR product families expose their own science-layer semantics."""

from pathlib import Path
import runpy
import tempfile
import unittest

import h5py
import numpy as np

from scientific_io_nisar import NisarReader
from scientific_io_nisar.formats import matches
from scientific_io_nisar.metadata import raw_metadata
from scientific_io_nisar.nisar import complex_metadata, coordinate

FIXTURES = Path(__file__).parent / "fixtures/nisar"
write_image = runpy.run_path(str(FIXTURES / "generate-nisar.py"))["write_nisar"]
write_insar = runpy.run_path(
    str(FIXTURES / "generate-nisar-interferometry.py")
)["write_insar"]
write_offsets = runpy.run_path(str(FIXTURES / "generate-nisar-offsets.py"))[
    "write_offsets"
]


class ProductLayerTests(unittest.TestCase):
    def test_all_science_layers_preserve_dimensions_quantity_and_coordinates(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            for kind in (
                "RSLC",
                "GSLC",
                "GCOV",
                "RIFG",
                "RUNW",
                "GUNW",
                "ROFF",
                "GOFF",
            ):
                with self.subTest(kind=kind):
                    source = Path(directory) / (kind + ".h5")
                    if kind in ("ROFF", "GOFF"):
                        write_offsets(source, kind)
                    elif kind in ("RIFG", "RUNW", "GUNW"):
                        write_insar(source, kind, width=6, height=4)
                    else:
                        write_image(
                            source,
                            kind,
                            half=True,
                            full_covariance=True,
                            width=6,
                            height=4,
                        )
                    self.assertTrue(matches(source))
                    first = NisarReader(source)
                    count = len(first.products)
                    first.close()
                    quantities = set()
                    for selection in range(1, count + 1):
                        reader = NisarReader(source, selection)
                        try:
                            info = reader.metadata()
                            self.assertEqual(info.format_name, "NISAR " + kind)
                            self.assertEqual(info.instrument, "LSAR")
                            self.assertEqual(
                                reader.get_data_size_as_tuple(),
                                (reader.dataset.shape,),
                            )
                            quantities.add(reader.sample_kind)
                            values = reader.read(slice(0, 2), slice(0, 3))
                            self.assertEqual(values.shape, (2, 3))
                            self.assertTrue(np.isfinite(values).any())
                            self.assertIsNotNone(reader.axes())
                            self.assertEqual(
                                complex_metadata(reader).ImageData.NumCols,
                                reader.dataset.shape[1],
                            )
                            if (
                                reader.product.get("layer")
                                == "wrappedInterferogram"
                            ):
                                self.assertEqual(
                                    reader.default_scaling, "phase"
                                )
                            if reader.product.get("sample_kind") == "category":
                                self.assertIn("Category interpretation", info)
                            if "estimation_layer" in reader.product:
                                self.assertIn("Offset estimation layer", info)
                            with self.assertRaisesRegex(
                                ValueError, "Native NISAR"
                            ):
                                reader.crop("unused", 0, 0, 1, 1)
                        finally:
                            reader.close()
                    self.assertTrue(quantities)
                    for invalid in (0, True, count + 1):
                        with self.assertRaisesRegex(ValueError, "selection"):
                            NisarReader(source, invalid)

    def test_raw_metadata_reads_small_values_but_not_raster_payloads(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "metadata.h5"
            with h5py.File(source, "w") as handle:
                handle.attrs["mission"] = "Test"
                handle.create_group("group").attrs["name"] = "Example"
                handle["scalar"] = 42
                handle["vector"] = np.arange(3)
                handle["raster"] = np.ones((3, 4))
                handle["large_vector"] = np.zeros(10001)
            info = raw_metadata(str(source))
            self.assertEqual(info["/"]["attributes"]["mission"], "Test")
            self.assertEqual(info["scalar"]["value"], 42)
            np.testing.assert_array_equal(info["vector"]["value"], [0, 1, 2])
            self.assertEqual(info["raster"]["shape"], (3, 4))
            self.assertNotIn("value", info["raster"])
            self.assertNotIn("value", info["large_vector"])
            self.assertFalse(matches(source))
            with h5py.File(source, "r+") as handle:
                handle["irregular"] = [0.0, 1.5, 2.0]
                self.assertIsNone(coordinate(handle, "irregular", 3))

    def test_invalid_product_variants_and_external_storage_are_rejected(self):
        from scientific_io_nisar.hdf_sources import local, scalar
        from scientific_io_nisar.nisar_insar import validate_layer

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "boundary.h5"
            with h5py.File(source, "w") as handle:
                handle["data"] = np.zeros((2, 3))
                handle["soft"] = h5py.SoftLink("/data")
                handle.create_dataset(
                    "external",
                    shape=(2, 3),
                    dtype="f4",
                    external=[("external.bin", 0, 24)],
                )
                self.assertEqual(scalar(handle, "data", "fallback"), "fallback")
                for name in ("soft", "external"):
                    with self.assertRaises(ValueError):
                        local(handle, name)
                for name, dtype, units, message in (
                    ("unwrappedPhase", "i2", "radians", "encoding"),
                    ("unwrappedPhase", "f4", "degrees", "units"),
                    ("alongTrackOffsetVariance", "f4", "meters", "units"),
                    ("coherenceMagnitude", "f4", "dB", "units"),
                ):
                    if name in handle:
                        del handle[name]
                    data = handle.create_dataset(
                        name, shape=(2, 3), dtype=dtype
                    )
                    data.attrs["units"] = np.bytes_(units)
                    with self.assertRaisesRegex(ValueError, message):
                        validate_layer(data, name)
            for kind, field, values, message in (
                ("RSLC", "HH", np.ones((4, 6), dtype="f4"), "complex floating"),
                ("GCOV", "HVHV", np.ones((2, 3), dtype="f4"), "share a grid"),
            ):
                write_image(source, kind, width=6, height=4)
                with h5py.File(source, "r+") as handle:
                    group = handle[
                        f"science/LSAR/{kind}/{'swaths' if kind == 'RSLC' else 'grids'}/frequencyA"
                    ]
                    del group[field]
                    group[field] = values
                with self.assertRaisesRegex(ValueError, message):
                    NisarReader(source)
            write_image(source, "RSLC", width=6, height=4)
            with h5py.File(source, "r+") as handle:
                identity = handle["science/LSAR/identification"]
                del identity["productType"]
                identity["productType"] = np.bytes_("OTHER")
            with self.assertRaisesRegex(ValueError, "not supported"):
                NisarReader(source)
            write_image(source, "GSLC", width=6, height=4)
            with h5py.File(source, "r+") as handle:
                del handle["science/LSAR/GSLC/grids/frequencyA/xCoordinates"]
            reader = NisarReader(source)
            try:
                self.assertIsNone(reader.axes())
                self.assertIn("Source pixels", reader.metadata()["Coordinates"])
            finally:
                reader.close()
            for kind, writer, path, message in (
                (
                    "RUNW",
                    write_insar,
                    "science/LSAR/RUNW/swaths/frequencyA/interferogram/HH/coherenceMagnitude",
                    "share dimensions",
                ),
                (
                    "GOFF",
                    write_offsets,
                    "science/LSAR/GOFF/grids/frequencyA/pixelOffsets/HH/layer1/alongTrackOffset",
                    "share dimensions",
                ),
            ):
                writer(source, kind)
                with h5py.File(source, "r+") as handle:
                    del handle[path]
                    handle[path] = np.ones((2, 3), dtype="f4")
                with self.assertRaisesRegex(ValueError, message):
                    NisarReader(source)

    def test_optional_time_and_fill_metadata_do_not_change_source_samples(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "optional.h5"
            write_image(source, "RSLC", width=6, height=4)
            with h5py.File(source, "r+") as handle:
                del handle["science/LSAR/RSLC/swaths/zeroDopplerTime"]
                handle["science/LSAR/RSLC/swaths/frequencyA/HH"].attrs[
                    "_FillValue"
                ] = [1.0, 2.0]
            reader = NisarReader(source)
            try:
                self.assertNotIn("Time reference", reader.metadata())
                self.assertIsNone(reader.axes())
                self.assertEqual(
                    reader.read(slice(1, 2), slice(2, 3))[0, 0], 9 + 18j
                )
            finally:
                reader.close()
