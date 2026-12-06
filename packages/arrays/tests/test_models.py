"""Typed models validate source choices and preserve JSON application boundaries."""

from dataclasses import FrozenInstanceError, replace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from scientific_io_arrays import (
    ArrayMetadata,
    ArrayConfiguration,
    ArrayReader,
    AxisConfiguration,
    CsvOptions,
    RawBinaryLayout,
    SourceInspection,
    inspect_source,
)


class ModelTests(unittest.TestCase):
    def test_metadata_keeps_native_shape_and_serializes_display_values(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "samples.npy"
            np.save(source, np.arange(12).reshape(3, 4))
            config = ArrayConfiguration(
                source=source,
                format="npy",
                shape=(3, 4),
                row_axis=0,
                column_axis=1,
                indices=(0, 0),
            )
            reader = ArrayReader(config)
            try:
                metadata = reader.metadata()
                self.assertIsInstance(metadata, ArrayMetadata)
                self.assertEqual(metadata.source_shape, (3, 4))
                self.assertEqual(metadata.source_file, source)
                self.assertEqual(metadata.slice_indices, (0, 0))
                self.assertEqual(metadata["Source shape"], "3 × 4")
                self.assertEqual(json.loads(metadata["Slice indices"]), [0, 0])
                self.assertEqual(
                    json.loads(json.dumps(metadata.to_dict())), dict(metadata)
                )
            finally:
                reader.close()

    def test_native_configuration_reads_without_transport_dictionaries(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "samples.bin"
            np.arange(12, dtype=">i2").tofile(source)
            config = ArrayConfiguration(
                source=source,
                format="raw",
                shape=(3, 4),
                row_axis=0,
                column_axis=1,
                indices=(0, 0),
                raw=RawBinaryLayout(dtype="int16", byte_order="big"),
                row=AxisConfiguration(
                    "Distance", unit="m", origin=10, spacing=-2
                ),
            )
            reader = ArrayReader(config)
            try:
                np.testing.assert_array_equal(
                    reader.read(slice(1, 3), slice(1, 4, 2)), [[5, 7], [9, 11]]
                )
                self.assertIs(reader.config, config)
                self.assertEqual(reader.axes()["row"]["spacing"], -2)
                with self.assertRaises(FrozenInstanceError):
                    config.row_axis = 1
            finally:
                reader.close()

    def test_json_configuration_round_trip_keeps_nested_choices(self):
        config = ArrayConfiguration(
            source=Path("table.csv"),
            format="csv",
            dataset="table",
            shape=(4,),
            row_axis=-1,
            column_axis=0,
            indices=(0,),
            csv=CsvOptions(
                delimiter=";",
                header_rows=1,
                layout="columns",
                value_column=2,
                x_column=0,
                dtype="complex128",
            ),
            column=AxisConfiguration("Time", unit="s", origin=3, spacing=0.25),
        )
        payload = json.loads(json.dumps(config.to_dict()))
        self.assertEqual(payload["csvLayout"], "columns")
        self.assertEqual(payload["dtype"], "complex128")
        self.assertEqual(ArrayConfiguration.from_mapping(payload), config)

    def test_invalid_configurations_fail_before_reading_source_files(self):
        config = ArrayConfiguration(
            source=Path("missing.npy"),
            format="npy",
            shape=(3, 4),
            row_axis=0,
            column_axis=1,
            indices=(0, 0),
        )
        for values in [
            dict(row_axis=1),
            dict(indices=(0, 4)),
            dict(shape=(0, 4)),
            dict(row_axis=True),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                replace(config, **values)
        for values in [
            dict(offset=-1),
            dict(offset=True),
            dict(byte_order="native"),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                RawBinaryLayout(**values)
        for values in [
            dict(delimiter="::"),
            dict(header_rows=True),
            dict(header_rows=10001),
            dict(value_column=-1),
            dict(x_column=-2),
            dict(layout="other"),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                CsvOptions(**values)
        for values in [
            dict(spacing=0),
            dict(origin=float("nan")),
            dict(unit="unknown"),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                AxisConfiguration("Row", **values)

    def test_inspection_models_serialize_the_existing_json_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "table.csv"
            source.write_text("time;value\n0;3\n1;4\n")
            inspection = inspect_source(str(source), CsvOptions(delimiter=";"))
            self.assertIsInstance(inspection, SourceInspection)
            self.assertEqual(inspection.datasets[0].shape, (2, 2))
            self.assertEqual(inspection.defaults.header_rows, 1)
            payload = json.loads(json.dumps(inspection.to_dict()))
            self.assertEqual(
                payload["datasets"],
                [
                    dict(
                        name="table",
                        shape=[2, 2],
                        dtype="float64",
                        supported=True,
                    )
                ],
            )
            self.assertEqual(
                payload["defaults"],
                dict(delimiter=";", headerRows=1, dtype="float64"),
            )
            self.assertEqual(payload["columns"], ["time", "value"])
            np.save(source.with_suffix(".npy"), np.array(5, dtype="int16"))
            scalar = inspect_source(str(source.with_suffix(".npy")))
            self.assertEqual(scalar.datasets[0].shape, ())
            self.assertNotIn("columns", scalar.to_dict())
            self.assertEqual(scalar.to_dict()["defaults"], {})

    def test_mutating_input_lists_does_not_change_normalized_configuration(
        self,
    ):
        values = dict(
            source="array.npy",
            format="npy",
            shape=[2, 3],
            indices=[0, 0],
            rowAxis=0,
            columnAxis=1,
        )
        config = ArrayConfiguration.from_mapping(values)
        values["shape"][0] = 100
        values["indices"][0] = 1
        self.assertEqual(config.shape, (2, 3))
        self.assertEqual(config.indices, (0, 0))


if __name__ == "__main__":
    unittest.main()
