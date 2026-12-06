"""Small shared types with no application or UI dependencies."""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Mapping
from os import PathLike
from typing import Any, Protocol, TypeAlias

import numpy as np

PathInput: TypeAlias = str | PathLike[str]
JsonObject: TypeAlias = dict[str, Any]
Metadata: TypeAlias = Mapping[str, Any]
ImageAxes: TypeAlias = dict[str, dict[str, Any]]
Samples: TypeAlias = np.ndarray


@dataclass(frozen=True)
class DatasetDescriptor:
    """Describe one stored array independently of a visualization choice."""

    id: str
    """Stable identifier within this opened product."""

    name: str
    """Human-readable source array name."""

    shape: tuple[int, ...]
    """Stored dimension lengths in original order."""

    dtype: str
    """Stored NumPy-compatible sample type before mask handling."""

    dimensions: tuple[str, ...]
    """Dimension labels corresponding to shape entries."""

    unit: str | None = None
    """Source physical sample unit, when explicitly provided."""


class DatasetReader(Protocol):
    """Minimal interface for browsing and reading numerical arrays."""

    def datasets(self) -> tuple[DatasetDescriptor, ...]:
        """Return available arrays without reading sample data."""
        ...

    def read_dataset(
        self, dataset_id: str, selection: tuple[slice, ...]
    ) -> Samples:
        """Read a selection in stored dimension order.

        Args:
            dataset_id: Identifier returned by datasets().
            selection: One positive-stride slice per dimension.

        Returns:
            Selected numerical samples; invalid samples may be represented by NaN.
        """
        ...

    def close(self) -> None:
        """Release source handles owned by the reader."""
        ...


# Third-party metadata objects remain dynamic at decoder-library boundaries.
ImageAxis: TypeAlias = dict[str, Any]
ScientificMetadata: TypeAlias = Any
Reader: TypeAlias = Any
FloatArray: TypeAlias = np.ndarray
DecodeGuard: TypeAlias = Any
