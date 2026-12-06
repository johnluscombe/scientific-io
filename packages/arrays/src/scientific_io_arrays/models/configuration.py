"""Declared source models for configuration data."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from .axis import AxisConfiguration
from .csv import CsvOptions
from .raw import RawBinaryLayout

ArrayFormat = Literal["raw", "npy", "npz", "mat", "hdf5", "csv"]


@dataclass(frozen=True)
class ArrayConfiguration:
    """Bind a numerical source, plane selection and coordinate interpretation."""

    source: Path
    """Local source file; no application descriptor or workspace is required."""

    format: ArrayFormat
    """Container family selected by inspection or the caller."""

    shape: tuple[int, ...]
    """Logical source dimensions, including dimensions fixed by indices."""

    row_axis: int
    """Zero-based row dimension, or -1 for a singleton row."""

    column_axis: int
    """Zero-based column dimension, or -1 for a singleton column."""

    indices: tuple[int, ...]
    """Fixed source index for every dimension outside the displayed plane."""

    dataset: str = ""
    """Variable or dataset identifier inside the source container."""

    raw: RawBinaryLayout = field(default_factory=RawBinaryLayout)
    """Raw sample encoding and header offset."""

    csv: CsvOptions = field(default_factory=CsvOptions)
    """CSV parsing and selected-column interpretation."""

    row: AxisConfiguration = field(
        default_factory=lambda: AxisConfiguration("Row")
    )
    """Physical or index coordinate interpretation for rows."""

    column: AxisConfiguration = field(
        default_factory=lambda: AxisConfiguration("Column")
    )
    """Physical or index coordinate interpretation for columns."""

    def __post_init__(self) -> None:
        """Validate immutable plane geometry before a reader acquires handles."""
        if not isinstance(self.source, (str, Path)) or not str(self.source):
            raise ValueError("Choose a local source path")
        object.__setattr__(self, "source", Path(self.source))
        object.__setattr__(self, "shape", tuple(self.shape))
        object.__setattr__(self, "indices", tuple(self.indices))
        if self.format not in ("raw", "npy", "npz", "mat", "hdf5", "csv"):
            raise ValueError("Unsupported data import format")
        if len(self.shape) > 16 or any(
            type(size) is not int or size < 1 for size in self.shape
        ):
            raise ValueError("Choose positive source dimensions")
        if len(self.indices) != len(self.shape) or any(
            type(index) is not int or not 0 <= index < self.shape[axis]
            for axis, index in enumerate(self.indices)
        ):
            raise ValueError("A slice index is outside its source dimension")
        if (
            any(
                type(axis) is not int or not -1 <= axis < len(self.shape)
                for axis in (self.row_axis, self.column_axis)
            )
            or self.row_axis >= 0
            and self.row_axis == self.column_axis
        ):
            raise ValueError("Choose different row and column dimensions")
        if not isinstance(self.dataset, str):
            raise ValueError("Source dataset names must be strings")
        for value, expected in (
            (self.raw, RawBinaryLayout),
            (self.csv, CsvOptions),
            (self.row, AxisConfiguration),
            (self.column, AxisConfiguration),
        ):
            if not isinstance(value, expected):
                raise TypeError(f"Expected {expected.__name__} configuration")

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> ArrayConfiguration:
        """Convert a JSON source interpretation into validated immutable models.

        Args:
            values: Source choices using the existing transport field names.

        Returns:
            A source configuration independent of any application marker fields.
        """
        shape = tuple(values.get("shape", ()))
        axes = {
            name: AxisConfiguration(
                label=values.get(name + "Label", name.title()),
                unit=values.get(name + "Unit", "pixel"),
                origin=values.get(name + "Origin", 0),
                spacing=values.get(name + "Spacing", 1),
                coordinates=values.get(name + "Coordinates", ""),
            )
            for name in ("row", "column")
        }
        return cls(
            source=values["source"],
            format=values["format"],
            dataset=values.get("dataset", ""),
            shape=shape,
            row_axis=values.get(
                "rowAxis", len(shape) - 2 if len(shape) > 1 else -1
            ),
            column_axis=values.get("columnAxis", len(shape) - 1),
            indices=tuple(values.get("indices", (0,) * len(shape))),
            raw=RawBinaryLayout(
                dtype=values.get("dtype", "float32")
                if values["format"] != "csv"
                else "float32",
                byte_order=values.get("byteOrder", "little"),
                offset=values.get("offset", 0),
            ),
            csv=CsvOptions.from_mapping(
                {
                    **values,
                    "dtype": values.get("dtype", "float64")
                    if values["format"] == "csv"
                    else "float64",
                }
            ),
            row=axes["row"],
            column=axes["column"],
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON interpretation without application-owned marker fields."""
        result = {
            "source": str(self.source),
            "format": self.format,
            "dataset": self.dataset,
            "shape": list(self.shape),
            "rowAxis": self.row_axis,
            "columnAxis": self.column_axis,
            "indices": list(self.indices),
            "dtype": self.csv.dtype if self.format == "csv" else self.raw.dtype,
            "byteOrder": self.raw.byte_order,
            "offset": self.raw.offset,
            "delimiter": self.csv.delimiter,
            "headerRows": self.csv.header_rows,
            "csvLayout": self.csv.layout,
            "valueColumn": self.csv.value_column,
            "xColumn": self.csv.x_column,
        }
        for name, axis in (("row", self.row), ("column", self.column)):
            result.update(
                {
                    name + "Label": axis.label,
                    name + "Unit": axis.unit,
                    name + "Origin": axis.origin,
                    name + "Spacing": axis.spacing,
                    name + "Coordinates": axis.coordinates,
                }
            )
        return result
