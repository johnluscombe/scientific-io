"""Selected-plane orientation, coordinate vectors and source rejection boundaries."""

from dataclasses import replace
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import h5py
import numpy as np
from scipy.io import savemat

from scientific_io_arrays import (
    ArrayConfiguration,
    ArrayReader,
    AxisConfiguration,
    CsvOptions,
    RawBinaryLayout,
)
from scientific_io_arrays.sources import (
    array_header,
    csv_options,
    csv_rows,
    inspect_source,
    open_array,
)


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def config(self, source, shape, **options):
        return ArrayConfiguration.from_mapping(
            dict(
                source=str(source),
                format=source.suffix[1:] if source.suffix != ".h5" else "hdf5",
                shape=shape,
                **options,
            )
        )

    def test_model_rejections_happen_before_file_io(self):
        config = self.config(self.root / "source.npy", (2, 3))
        for changes in (
            {"source": ""},
            {"format": "unknown"},
            {"dataset": None},
            {"indices": (0,)},
            {"row_axis": 1, "column_axis": 1},
            {"shape": (0, 3)},
            {"raw": {}},
            {"csv": {}},
            {"row": {}},
            {"column": {}},
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaises((ValueError, TypeError)),
            ):
                replace(config, **changes)
        for kwargs in (
            {"label": ""},
            {"label": "x", "coordinates": 2},
            {"label": "x", "unit": "feet"},
            {"label": "x", "spacing": 0},
            {"label": "x", "origin": np.nan},
        ):
            with self.assertRaises(ValueError):
                AxisConfiguration(**kwargs)
        for kwargs in ({"dtype": ""}, {"byte_order": "native"}, {"offset": -1}):
            with self.assertRaises(ValueError):
                RawBinaryLayout(**kwargs)
        for kwargs in (
            {"dtype": ""},
            {"delimiter": "::"},
            {"header_rows": -1},
            {"layout": "other"},
            {"value_column": -1},
            {"x_column": -2},
        ):
            with self.assertRaises(ValueError):
                CsvOptions(**kwargs)

    def test_transposed_planes_channel_selection_scalars_and_rejections(self):
        source = self.root / "cube.npy"
        values = np.arange(24).reshape(2, 3, 4)
        np.save(source, values)
        config = self.config(source, values.shape, rowAxis=2, columnAxis=1)
        reader = ArrayReader(config, band=2)
        try:
            self.assertEqual(reader.get_data_size_as_tuple(), ((4, 3),))
            np.testing.assert_array_equal(
                reader.read(slice(None), slice(None)), values[1].T
            )
            self.assertEqual(
                reader.read(slice(0, 1), slice(0, 1), squeeze=True), 12
            )
            for index, rows, columns in (
                (1, slice(None), slice(None)),
                (0, slice(None, None, -1), slice(None)),
                (0, slice(None), slice(None, None, -1)),
            ):
                with self.assertRaisesRegex(ValueError, "positive strides"):
                    reader.read(rows, columns, index)
        finally:
            reader.close()
        for band in (0, 3, True):
            with self.assertRaisesRegex(ValueError, "Source slice"):
                ArrayReader(config, band=band)
        with self.assertRaisesRegex(ValueError, "pixel limit"):
            ArrayReader(config, max_pixels=1)
        with self.assertRaisesRegex(ValueError, "dimensions changed"):
            ArrayReader(replace(config, shape=(2, 3, 5)))
        for values in (np.array(42), np.arange(3), np.array(["text"])):
            np.save(source, values)
            config = self.config(source, values.shape)
            if values.dtype.kind == "U":
                with self.assertRaisesRegex(ValueError, "dense numeric"):
                    ArrayReader(config)
                continue
            reader = ArrayReader(config)
            try:
                actual = reader.read(slice(None), slice(None))
                np.testing.assert_array_equal(
                    actual.reshape(values.shape), values
                )
                if values.ndim == 0:
                    self.assertEqual(
                        reader.metadata()["Source shape"], "Scalar"
                    )
            finally:
                reader.close()

    def test_integer_readout_refuses_values_beyond_exact_float_precision(self):
        source = self.root / "integer.npy"
        for values, accepted in (
            ([2**53], True),
            ([2**53 + 1], False),
            ([-(2**53) - 1], False),
            ([], True),
        ):
            array = np.array(values, dtype="int64")
            if not values:
                # Empty selections are supported even when the source is nonempty.
                array = np.array([2**53 + 1], dtype="uint64")
            np.save(source, array)
            reader = ArrayReader(self.config(source, array.shape))
            try:
                if accepted:
                    self.assertEqual(
                        reader.read(
                            slice(None),
                            slice(0, 0) if not values else slice(None),
                        ).size,
                        len(values),
                    )
                else:
                    with self.assertRaisesRegex(ValueError, "2\\^53"):
                        reader.read(slice(None), slice(None))
            finally:
                reader.close()

    def test_hdf_and_matlab_coordinates_and_complex_storage(self):
        source = self.root / "coordinates.h5"
        with h5py.File(source, "w") as handle:
            handle["data"] = np.arange(6).reshape(2, 3)
            handle["x"] = [1.0, 3.0, 7.0]
            handle["y"] = [20.0, 10.0]
            handle["bad_length"] = [1.0]
            handle["bad_values"] = [1.0, np.inf, 3.0]
            handle["complex"] = [1j, 2j, 3j]
            handle["soft"] = h5py.SoftLink("/data")
            handle.create_group("group")
        config = self.config(
            source,
            (2, 3),
            dataset="/data",
            rowCoordinates="/y",
            columnCoordinates="/x",
        )
        reader = ArrayReader(config)
        try:
            self.assertEqual(reader.axes()["column"]["values"], [1.0, 3.0, 7.0])
            self.assertEqual(reader.axes()["row"]["origin"], 20.0)
        finally:
            reader.close()
        for coordinates, message in (
            ("/bad_length", "length"),
            ("/bad_values", "finite real"),
            ("/complex", "finite real"),
        ):
            with self.assertRaisesRegex(ValueError, message):
                ArrayReader(
                    replace(
                        config,
                        column=AxisConfiguration("X", coordinates=coordinates),
                    )
                )
        with patch("scientific_io_arrays.plane.MAX_COORDINATES", 1):
            with self.assertRaisesRegex(ValueError, "32768"):
                ArrayReader(config)
        for name in ("/soft", "/group", "/missing", "/data/child", ""):
            with self.subTest(name=name), self.assertRaises(ValueError):
                open_array(replace(config, dataset=name))
        mat = self.root / "complex.mat"
        compound = np.empty((3, 2), dtype=[("real", "f8"), ("imag", "f8")])
        compound["real"] = np.arange(6).reshape(3, 2)
        compound["imag"] = 2
        with h5py.File(mat, "w") as handle:
            handle["data"] = compound
            handle["x"] = [1.0, 2.0, 3.0]
        self.assertTrue(inspect_source(str(mat)).datasets[0].supported)
        reader = ArrayReader(
            self.config(mat, (2, 3), dataset="/data", columnCoordinates="/x")
        )
        try:
            np.testing.assert_array_equal(
                reader.read(slice(None), slice(None)), compound["real"].T + 2j
            )
            self.assertEqual(reader.sample_kind, "complex")
        finally:
            reader.close()

    def test_csv_column_selection_coordinates_blanks_and_bad_input(self):
        source = self.root / "table.csv"
        source.write_text(
            "# source\nTime;Value;Note\n1;2+3j;sample\n4;;sample\n7;8-1j;sample\n\n"
        )
        options = dict(
            delimiter=";",
            headerRows=2,
            csvLayout="columns",
            valueColumn=1,
            xColumn=0,
            dtype="complex128",
        )
        info = inspect_source(str(source), options)
        self.assertEqual(info.columns, ["Time", "Value", "Note"])
        with self.assertRaisesRegex(ValueError, "finite real"):
            ArrayReader(self.config(source, (3,), **options))
        options["xColumn"] = -1
        reader = ArrayReader(self.config(source, (3,), **options))
        try:
            result = reader.read(slice(None), slice(None))
            self.assertEqual(result[0, 0], 2 + 3j)
            self.assertTrue(np.isnan(result[0, 1]))
            # Complex CSV coordinate interpretation is rejected explicitly.
        finally:
            reader.close()

    def test_csv_real_coordinates_and_invalid_rows(self):
        source = self.root / "table.csv"
        source.write_text("# Source\nTime,Value\n1,2\n4,5\n7,8\n")
        config = self.config(
            source, (3,), csvLayout="columns", valueColumn=1, xColumn=0
        )
        reader = ArrayReader(config)
        try:
            self.assertEqual(reader.axes()["column"]["values"], [1.0, 4.0, 7.0])
            np.testing.assert_array_equal(
                reader.read(slice(None), slice(None)), [[2, 5, 8]]
            )
        finally:
            reader.close()
        with self.assertRaisesRegex(ValueError, "column is outside"):
            open_array(
                replace(
                    config, csv=CsvOptions(layout="columns", value_column=3)
                )
            )
        for content, message in (
            ("1,2\n3\n", "different column"),
            ("1,no\n", "nonnumeric"),
            ("# comment\n\n", "no numeric"),
        ):
            source.write_text(content)
            with self.assertRaisesRegex(ValueError, message):
                csv_rows(source, CsvOptions(delimiter=",", header_rows=0))
        source.write_text("1,2\n3,4\n")
        with patch("scientific_io_arrays.sources.MAX_CSV_CELLS", 2):
            with self.assertRaisesRegex(ValueError, "4 million"):
                csv_rows(source, CsvOptions())
        source.write_text("\n# label\n1\n2\n")
        self.assertEqual(csv_options(source, CsvOptions()).header_rows, 2)

    def test_container_inspection_limits_and_untrusted_members(self):
        stream = io.BytesIO()
        np.lib.format.write_array(stream, np.arange(3), version=(2, 0))
        stream.seek(0)
        self.assertEqual(array_header(stream)[0], (3,))
        with self.assertRaisesRegex(ValueError, "Unsupported NPY"):
            array_header(io.BytesIO(b"\x93NUMPY\x04\x00"))
        archive = self.root / "source.npz"
        np.savez(archive, a=np.arange(3))
        config = self.config(archive, (3,), dataset="a")
        with patch("scientific_io_arrays.sources.MAX_MATERIALIZED_BYTES", 1):
            self.assertFalse(inspect_source(str(archive)).datasets[0].supported)
            with self.assertRaisesRegex(ValueError, "512 MiB"):
                open_array(config)
        with patch("scientific_io_arrays.sources.MAX_DATASETS", 0):
            with self.assertRaisesRegex(ValueError, "2000"):
                inspect_source(str(archive))
        with zipfile.ZipFile(archive, "a") as output:
            output.writestr("note.txt", "ignore")
            output.writestr("a.npy", stream.getvalue())
        with self.assertRaisesRegex(ValueError, "duplicate"):
            inspect_source(str(archive))
        raw = self.root / "data.bin"
        raw.write_bytes(b"abc")
        for dtype in ("object", "uint16"):
            with self.assertRaises(ValueError):
                open_array(
                    ArrayConfiguration(
                        source=raw,
                        format="raw",
                        shape=(3,),
                        row_axis=-1,
                        column_axis=0,
                        indices=(0,),
                        raw=RawBinaryLayout(dtype=dtype),
                    )
                )
        bad = self.root / "broken.h5"
        bad.write_bytes(b"no HDF5")
        with self.assertRaisesRegex(ValueError, "Expected a local"):
            inspect_source(str(bad))
        mat = self.root / "source.mat"
        savemat(mat, {"a": np.arange(3), "text": "hello"})
        for dataset in ("missing", "text"):
            with self.assertRaisesRegex(ValueError, "dense numeric"):
                open_array(self.config(mat, (1, 3), dataset=dataset))
        with patch("scientific_io_arrays.sources.MAX_DATASETS", 0):
            with self.assertRaisesRegex(ValueError, "2000"):
                inspect_source(str(mat))
        with h5py.File(bad, "w") as handle:
            handle["data"] = np.arange(3)
        with patch("scientific_io_arrays.sources.MAX_DATASETS", 0):
            with self.assertRaisesRegex(ValueError, "2000"):
                inspect_source(str(bad))

    def test_numpy_coordinate_vectors_close_their_separate_mapping(self):
        source = self.root / "vector.npy"
        np.save(source, [2.0, 4.0, 9.0])
        config = self.config(source, (3,), columnCoordinates="array")
        reader = ArrayReader(config)
        try:
            self.assertEqual(reader.axes()["column"]["values"], [2, 4, 9])
            self.assertEqual(inspect_source(str(source), config).format, "npy")
        finally:
            reader.close()
