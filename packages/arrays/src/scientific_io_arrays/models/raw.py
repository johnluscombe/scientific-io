"""Declared source models for raw data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class RawBinaryLayout:
    """Describe binary sample encoding; dimensions belong to the array configuration."""

    dtype: str = "float32"
    """NumPy-compatible stored sample type."""

    byte_order: Literal["little", "big"] = "little"
    """Byte order of multi-byte source samples."""

    offset: int = 0
    """Number of header bytes preceding the first sample."""

    def __post_init__(self) -> None:
        """Reject invalid encodings and offsets before opening a source."""
        if not isinstance(self.dtype, str) or not self.dtype:
            raise ValueError("Choose a nonempty source sample type")
        if self.byte_order not in ("little", "big"):
            raise ValueError("Choose a valid byte order")
        if type(self.offset) is not int or self.offset < 0:
            raise ValueError("Choose a nonnegative raw header offset")
