"""Declared source models for csv data."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal


@dataclass(frozen=True)
class CsvOptions:
    """Describe CSV parsing independently of array-plane geometry."""

    delimiter: str = "auto"
    """Single-character separator, or auto for bounded detection."""

    header_rows: int | None = None
    """Leading row count; None requests automatic detection."""

    layout: Literal["matrix", "columns"] = "matrix"
    """Interpret the whole table or one selected value column."""

    value_column: int = 0
    """Zero-based measurement column for column-oriented data."""

    x_column: int = -1
    """Zero-based coordinate column, or -1 for index coordinates."""

    dtype: str = "float64"
    """Requested numeric interpretation; complex types preserve imaginary values."""

    def __post_init__(self) -> None:
        """Reject malformed CSV choices before scanning file contents."""
        if not isinstance(self.delimiter, str) or (
            self.delimiter != "auto" and len(self.delimiter) != 1
        ):
            raise ValueError("Choose a single CSV separator")
        if self.header_rows is not None and (
            type(self.header_rows) is not int
            or not 0 <= self.header_rows <= 10000
        ):
            raise ValueError("CSV header row count must be between 0 and 10000")
        if self.layout not in ("matrix", "columns"):
            raise ValueError("Choose a valid CSV layout")
        if type(self.value_column) is not int or self.value_column < 0:
            raise ValueError("Choose a nonnegative CSV value column")
        if type(self.x_column) is not int or self.x_column < -1:
            raise ValueError(
                "Choose a CSV coordinate column or index coordinates"
            )
        if not isinstance(self.dtype, str) or not self.dtype:
            raise ValueError("Choose a nonempty CSV sample type")

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> CsvOptions:
        """Interpret JSON parsing options using the established camel-case keys.

        Args:
            values: CSV choices received from an application adapter.

        Returns:
            Validated parsing options with explicit defaults.
        """
        return cls(
            delimiter=values.get("delimiter", "auto"),
            header_rows=values.get("headerRows"),
            layout=values.get("csvLayout", "matrix"),
            value_column=values.get("valueColumn", 0),
            x_column=values.get("xColumn", -1),
            dtype=values.get("dtype", "float64"),
        )
