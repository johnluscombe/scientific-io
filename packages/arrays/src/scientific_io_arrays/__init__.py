"""Scientific array discovery and configured numerical plane access."""

from .metadata import ArrayMetadata
from .models import (
    ArrayConfiguration,
    AxisConfiguration,
    CsvOptions,
    DatasetInfo,
    RawBinaryLayout,
    SourceDefaults,
    SourceInspection,
)
from .sources import inspect_source, open_array
from .plane import ArrayReader

__all__ = [
    "ArrayMetadata",
    "ArrayConfiguration",
    "AxisConfiguration",
    "CsvOptions",
    "DatasetInfo",
    "RawBinaryLayout",
    "SourceDefaults",
    "SourceInspection",
    "inspect_source",
    "open_array",
    "ArrayReader",
]
