"""Source identity and plane selection for imported numerical arrays."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scientific_io_core.metadata import MetadataModel

from .models.configuration import ArrayFormat


@dataclass(frozen=True, kw_only=True, eq=False)
class ArrayMetadata(MetadataModel):
    """Describe an array using native values and explicit display serialization."""

    source_format: ArrayFormat
    """Container or interpretation used to read the array."""

    source_file: Path
    """Local source file containing the selected data."""

    dataset: str
    """Selected variable or dataset path; empty for an unnamed array."""

    source_shape: tuple[int, ...]
    """Dimensions of the complete source array before plane selection."""

    pixel_type: str
    """NumPy dtype of the stored source samples."""

    row_dimension: int
    """Source dimension displayed vertically, or -1 for a scalar dimension."""

    column_dimension: int
    """Source dimension displayed horizontally, or -1 for a scalar dimension."""

    slice_indices: tuple[int, ...]
    """Selected index in each source dimension outside the displayed plane."""

    def to_dict(self) -> dict[str, Any]:
        """Return the established display labels and JSON-compatible values."""
        return {
            "Format": self.source_format.upper() + " data",
            "Source file": str(self.source_file),
            "Dataset": self.dataset or "Raw array",
            "Source shape": " × ".join(map(str, self.source_shape)) or "Scalar",
            "Pixel type": self.pixel_type,
            "Row dimension": self.row_dimension,
            "Column dimension": self.column_dimension,
            "Slice indices": json.dumps(self.slice_indices),
            "Values": "Stored numeric samples; no calibration inferred",
        }
