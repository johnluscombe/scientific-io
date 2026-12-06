"""Declared source models for inspection data."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from .configuration import ArrayFormat


@dataclass(frozen=True)
class DatasetInfo:
    """Describe an inspected variable, including unsupported source encodings."""

    name: str
    """Source variable or hierarchy identifier."""

    shape: tuple[int, ...]
    """Logical source dimensions in stored or declared MATLAB order."""

    dtype: str
    """Original sample type, even when it cannot be opened numerically."""

    supported: bool
    """Whether the current reader can safely open this variable."""

    def to_dict(self) -> dict[str, Any]:
        """Return the JSON-compatible variable description used by adapters."""
        return {
            "name": self.name,
            "shape": list(self.shape),
            "dtype": self.dtype,
            "supported": self.supported,
        }


@dataclass
class SourceDefaults:
    """Suggested interpretation fields discovered from source headers."""

    shape: tuple[int, ...] | None = None
    """Suggested raw source shape when dimensions are not embedded."""

    dtype: str | None = None
    """Suggested numeric sample type."""

    delimiter: str | None = None
    """Detected CSV separator."""

    header_rows: int | None = None
    """Detected CSV header row count."""

    def to_dict(self) -> dict[str, Any]:
        """Serialize only defaults actually supplied by source inspection."""
        values = {
            "shape": list(self.shape) if self.shape is not None else None,
            "dtype": self.dtype,
            "delimiter": self.delimiter,
            "headerRows": self.header_rows,
        }
        return {
            key: value for key, value in values.items() if value is not None
        }


@dataclass
class SourceInspection:
    """Describe a container without deciding how an application displays it."""

    format: ArrayFormat = "raw"
    """Recognized container family, or raw when interpretation is needed."""

    datasets: list[DatasetInfo] = field(default_factory=list)
    """Inspected source variables in discovery order."""

    defaults: SourceDefaults = field(default_factory=SourceDefaults)
    """Suggested parsing or layout settings."""

    notes: list[str] = field(default_factory=list)
    """Reader limitations and source interpretation notices."""

    columns: list[str] | None = None
    """CSV captions; None means this is not a tabular source."""

    def to_dict(self) -> dict[str, Any]:
        """Return the established JSON inspection payload for application adapters."""
        result = {
            "format": self.format,
            "datasets": [item.to_dict() for item in self.datasets],
            "defaults": self.defaults.to_dict(),
            "notes": list(self.notes),
        }
        if self.columns is not None:
            result["columns"] = list(self.columns)
        return result
