"""Read a configured numerical plane independently of application descriptors."""

from __future__ import annotations

import math
from typing import Any
from collections.abc import Mapping
from .metadata import ArrayMetadata
from .models import ArrayConfiguration
import numpy as np
from .sources import numeric, open_array

MAX_COORDINATES = 32768


class ArrayReader:
    """Expose one configured numeric plane using read-only, windowed source access."""

    value_label = "Source value"

    def __init__(
        self,
        config: ArrayConfiguration | Mapping[str, Any],
        band: int = 1,
        max_pixels: int = 0,
    ) -> None:
        """Bind a source variable, plane dimensions, and optional slice selector.

        Args:
            config: Persisted source interpretation from the import dialog.
            band: One-based selection along the first additional dimension.
            max_pixels: Maximum displayed plane pixels; zero disables the limit.
        """
        config = (
            config
            if isinstance(config, ArrayConfiguration)
            else ArrayConfiguration.from_mapping(config)
        )
        self.config = config
        self.owner = None
        self.array, self.owner, self.reversed = open_array(config)
        try:
            self.shape = (
                tuple(reversed(self.array.shape))
                if self.reversed
                else self.array.shape
            )
            if tuple(config.shape) != tuple(self.shape):
                raise ValueError(
                    "Source dimensions changed; import this file again to choose a new layout"
                )
            self.compound = self.reversed and set(
                self.array.dtype.names or ()
            ) == {"real", "imag"}
            if not numeric(self.array.dtype) and not self.compound:
                raise ValueError(
                    "Only dense numeric arrays are supported; object, string, and structured arrays cannot be opened"
                )
            self.sample_kind = (
                "complex"
                if self.compound or self.array.dtype.kind == "c"
                else "detected"
            )
            self.row_axis, self.column_axis = (
                config.row_axis,
                config.column_axis,
            )
            self.height = self.shape[self.row_axis] if self.row_axis >= 0 else 1
            self.width = (
                self.shape[self.column_axis] if self.column_axis >= 0 else 1
            )
            if max_pixels and self.height * self.width > max_pixels:
                raise ValueError(
                    "Imported plane exceeds the configured source pixel limit"
                )
            self.indices = list(config.indices)
            self.slice_axis = next(
                (
                    axis
                    for axis, size in enumerate(self.shape)
                    if axis not in (self.row_axis, self.column_axis)
                    and 1 < size <= 4096
                ),
                None,
            )
            if self.slice_axis is not None:
                if (
                    type(band) is not int
                    or not 1 <= band <= self.shape[self.slice_axis]
                ):
                    raise ValueError(
                        "Source slice is outside the available range"
                    )
                self.indices[self.slice_axis] = band - 1
            self.band = band
            self._axes = self._coordinate_axes()
        except Exception:
            self.close()
            raise

    def get_data_size_as_tuple(self) -> tuple:
        """Return the configured image plane dimensions."""
        return ((self.height, self.width),)

    def read(
        self, rows: slice, columns: slice, index: int = 0, squeeze: bool = False
    ) -> Any:
        """Read an exact plane window without changing the source array.

        Args:
            rows: Source row slice and positive stride.
            columns: Source column slice and positive stride.
            index: Image index; only zero is supported.
            squeeze: Whether singleton output dimensions may be removed.
        """
        if index != 0 or (rows.step or 1) < 1 or (columns.step or 1) < 1:
            raise ValueError(
                "Array reads require image index zero and positive strides"
            )
        key = [
            rows
            if axis == self.row_axis
            else columns
            if axis == self.column_axis
            else self.indices[axis]
            for axis in range(len(self.shape))
        ]
        value = np.asarray(
            self.array[tuple(reversed(key)) if self.reversed else tuple(key)]
        )
        if self.compound:
            value = value["real"] + 1j * value["imag"]
        if self.reversed and value.ndim > 1:
            value = value.transpose(tuple(reversed(range(value.ndim))))
        if (
            self.row_axis >= 0
            and self.column_axis >= 0
            and self.row_axis > self.column_axis
        ):
            value = value.T
        row_count = len(range(*rows.indices(self.height)))
        column_count = len(range(*columns.indices(self.width)))
        value = value.reshape(row_count, column_count)
        if (
            value.dtype.kind in "iu"
            and value.dtype.itemsize == 8
            and value.size
            and (
                np.any(value > 2**53)
                or value.dtype.kind == "i"
                and np.any(value < -(2**53))
            )
        ):
            raise ValueError(
                "Integer samples outside ±2^53 cannot be represented exactly by floating-point numerical readouts"
            )
        return np.squeeze(value) if squeeze else value

    def _coordinate_axes(self) -> dict:
        """Resolve explicit coordinate arrays or regular user-supplied axes."""
        axes = {}
        for name, length, configuration in (
            ("row", self.height, self.config.row),
            ("column", self.width, self.config.column),
        ):
            axis = {
                "label": configuration.label,
                "unit": configuration.unit,
                "origin": configuration.origin,
                "spacing": configuration.spacing,
            }
            dataset = configuration.coordinates
            if (
                name == "column"
                and self.config.format == "csv"
                and self.config.csv.layout == "columns"
                and self.config.csv.x_column >= 0
            ):
                dataset = "__csv_x__"
            if dataset:
                if length > MAX_COORDINATES:
                    raise ValueError(
                        "Exact coordinate arrays are limited to 32768 values; use regular coordinates or pixel indices"
                    )
                values, owner, _ = open_array(self.config, dataset)
                try:
                    if math.prod(values.shape) != length:
                        raise ValueError(
                            f"{name.title()} coordinate array length does not match the display dimension"
                        )
                    vector = np.asarray(
                        values[()] if hasattr(values, "file") else values
                    ).reshape(-1)
                    if (
                        vector.dtype.kind not in "buif"
                        or len(vector) != length
                        or not np.isfinite(vector).all()
                    ):
                        raise ValueError(
                            f"{name.title()} coordinates must be a finite real vector matching the displayed dimension"
                        )
                    axis["values"] = vector.astype(float).tolist()
                    axis["origin"] = float(vector[0])
                finally:
                    if owner is not None:
                        owner.close()
                    mapping = getattr(values, "_mmap", None)
                    if mapping is not None:
                        mapping.close()
            axes[name] = axis
        return axes

    def axes(self) -> dict:
        """Return configured coordinates without inferring unsupported physical units."""
        return self._axes

    def metadata(self) -> ArrayMetadata:
        """Describe source identity, exact layout, and selected plane."""
        return ArrayMetadata(
            source_format=self.config.format,
            source_file=self.config.source,
            dataset=self.config.dataset,
            source_shape=tuple(self.shape),
            pixel_type=str(self.array.dtype),
            row_dimension=self.row_axis,
            column_dimension=self.column_axis,
            slice_indices=tuple(self.indices),
        )

    def close(self) -> None:
        """Release the source file owner without writing or flushing source samples."""
        if self.owner is not None:
            self.owner.close()
            self.owner = None
        mapping = getattr(getattr(self, "array", None), "_mmap", None)
        if mapping is not None:
            mapping.close()
