"""Bounded reads of JPL AIRSAR compressed POLSAR and integrated TOPSAR.

The 2003 integrated-processor format uses 50-character ASCII header fields.
Image rows may contain padding; header offsets are absolute byte positions.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scientific_io_core.constants import DEFAULT_SOURCE_PIXEL_LIMIT

from .metadata_models import AirsarMetadata


POWER_LAYERS = ("HH power", "HV power", "VV power")
STOKES_LAYERS = (
    "M11",
    "M12",
    "M13",
    "M14",
    "M22",
    "M23",
    "M24",
    "M33",
    "M34",
    "M44",
)


def is_airsar(file_path: str | Path) -> bool:
    """Return whether a source starts with the integrated AIRSAR header.

    Args:
        file_path: Candidate local product.

    Returns:
        True for an AIRSAR header; unrelated binary files are left unclaimed.
    """
    try:
        with Path(file_path).open("rb") as source:
            return source.read(50).startswith(b"RECORD LENGTH IN BYTES")
    except OSError:
        return False


@dataclass(frozen=True)
class AirsarHeader:
    """Fixed-width source header, retaining every original ASCII field."""

    fields: tuple[str, ...]
    """One-based specification fields stored in zero-based order."""

    @classmethod
    def read(cls, path: Path, offset: int, count: int) -> AirsarHeader:
        """Read a bounded header block.

        Args:
            path: Source product.
            offset: Absolute header start in bytes.
            count: Maximum number of fixed-width fields.

        Returns:
            Parsed fields, rejecting truncated or non-ASCII headers.
        """
        if offset < 0 or offset + count * 50 > path.stat().st_size:
            raise ValueError("Truncated or invalid AIRSAR header offset")
        with path.open("rb") as source:
            source.seek(offset)
            text = source.read(count * 50).decode("ascii")
        return cls(
            tuple(
                text[start : start + 50].strip()
                for start in range(0, len(text), 50)
            )
        )

    def value(self, number: int) -> str:
        """Extract a header value after '=' or its fixed descriptor columns.

        Args:
            number: One-based field number from the JPL specification.

        Returns:
            Source text with descriptor and outer padding removed.
        """
        text = self.fields[number - 1]
        return (
            text.split("=", 1)[1].strip() if "=" in text else text[40:].strip()
        )

    def number(self, field: int, default: float | None = None) -> float:
        """Parse one finite numeric field.

        Args:
            field: One-based header field number.
            default: Value used only for an empty optional field.

        Returns:
            Finite source value, rejecting malformed numbers.
        """
        text = self.value(field)
        if not text and default is not None:
            return default
        try:
            value = float(text.replace("D", "E"))
            if math.isfinite(value):
                return value
        except ValueError:
            pass
        raise ValueError(f"Invalid AIRSAR numeric header field {field}")

    def integer(self, field: int, default: int | None = None) -> int:
        """Read an integral dimension or offset without silently truncating.

        Args:
            field: One-based header field number.
            default: Optional fallback for an empty field.

        Returns:
            Exact integer value.
        """
        value = self.number(field, default)
        if value != int(value):
            raise ValueError(f"Nonintegral AIRSAR header field {field}")
        return int(value)


class AirsarReader:
    """Memory-map one AIRSAR measurement and decode requested windows only."""

    sample_kind = "detected"
    reader_type = "TIFF"
    crop_error = "Native AIRSAR cropping is not supported; export a display raster instead"

    def __init__(
        self,
        file_path: str | Path,
        selection: int = 1,
        max_pixels: int = DEFAULT_SOURCE_PIXEL_LIMIT,
    ) -> None:
        """Validate source layout before mapping its samples.

        Args:
            file_path: Standalone AIRSAR POLSAR or TOPSAR file.
            selection: One-based power or Stokes measurement selector.
            max_pixels: Source pixel limit; zero disables it.
        """
        self.path = Path(file_path).resolve()
        if not is_airsar(self.path):
            raise ValueError("Not an integrated AIRSAR product")
        self.header = AirsarHeader.read(self.path, 0, 20)
        self.record_bytes = self.header.integer(1)
        self.shape = (self.header.integer(4), self.header.integer(3))
        self.sample_bytes = self.header.integer(5)
        self.offset = self.header.integer(13)
        if min(self.shape) <= 0 or (
            max_pixels and math.prod(self.shape) > max_pixels
        ):
            raise ValueError(
                "Invalid AIRSAR dimensions or product exceeds maxTiffPixels"
            )
        if (
            self.sample_bytes <= 0
            or self.record_bytes < self.shape[1] * self.sample_bytes
        ):
            raise ValueError(
                "AIRSAR record length is smaller than its sample payload"
            )
        if (
            self.offset < 1000
            or self.offset
            + (self.shape[0] - 1) * self.record_bytes
            + self.shape[1] * self.sample_bytes
            > self.path.stat().st_size
        ):
            raise ValueError("Truncated AIRSAR image or invalid data offset")
        if self.header.value(15).upper() != "RANGE":
            raise ValueError("Only AIRSAR RANGE line format is supported")
        self.parameters = self._optional_header(14, 100)
        self.dem = self._optional_header(17, 20)
        self.calibration = self._optional_header(16, 20)
        encoding = self.header.value(7).upper()
        suffix = self.path.suffix.lower()
        projection = self.header.value(8).upper()
        if projection not in ("GROUND", "SLANT"):
            raise ValueError("Unsupported AIRSAR range projection")
        self.topsar = projection == "GROUND"
        self.kind = "polarimetry"
        self.layer_names = POWER_LAYERS + STOKES_LAYERS
        dtype = np.dtype("i1")
        if encoding == "COMPRESSED" and self.sample_bytes == 10:
            pass
        elif encoding == "INTEGER*2" and self.sample_bytes == 2 and self.topsar:
            if self.dem is None and suffix != ".vvi2":
                raise ValueError(
                    "AIRSAR elevation requires a DEM header; VV amplitude requires .vvi2"
                )
            dtype = np.dtype(">i2")
            self.kind = "elevation" if self.dem is not None else "VV amplitude"
            self.layer_names = (
                ("Elevation (m)",) if self.dem else ("VV stored amplitude",)
            )
        elif (
            encoding == "BYTE"
            and self.sample_bytes == 1
            and self.topsar
            and suffix in (".inc", ".incgr", ".cor", ".corgr")
        ):
            dtype = np.dtype("u1")
            self.kind = (
                "incidence" if suffix.startswith(".inc") else "correlation"
            )
            self.layer_names = (
                "Incidence angle (degrees)"
                if self.kind == "incidence"
                else "Correlation",
            )
        else:
            raise ValueError(
                f"Unsupported AIRSAR encoding: {encoding}; compressed scattering matrices and VAX synoptic products are not supported"
            )
        if type(selection) is not int or not 1 <= selection <= len(
            self.layer_names
        ):
            raise ValueError(
                "AIRSAR layer selection is outside the available range"
            )
        self.selection = selection
        self.value_label = self.layer_names[selection - 1]
        self.samples = np.memmap(self.path, dtype="u1", mode="r")
        shape = (*self.shape, 10) if self.kind == "polarimetry" else self.shape
        strides = (
            (self.record_bytes, 10, 1)
            if self.kind == "polarimetry"
            else (self.record_bytes, dtype.itemsize)
        )
        self.array = np.ndarray(
            shape,
            dtype=dtype,
            buffer=self.samples,
            offset=self.offset,
            strides=strides,
        )

    def _optional_header(self, field: int, count: int) -> AirsarHeader | None:
        """Read an optional block only within the declared metadata area.

        Args:
            field: Main-header field containing its absolute offset.
            count: Number of 50-byte fields in the block.

        Returns:
            Header or None when the source declares no such block.
        """
        offset = self.header.integer(field, 0)
        if not offset:
            return None
        if offset < 1000 or offset + count * 50 > self.offset:
            raise ValueError("AIRSAR auxiliary header overlaps image data")
        return AirsarHeader.read(self.path, offset, count)

    def get_data_size_as_tuple(self) -> tuple[tuple[int, int], ...]:
        """Return dimensions of the selected source measurement."""
        return (self.shape,)

    def read(
        self, rows: slice, columns: slice, index: int = 0, squeeze: bool = False
    ) -> np.ndarray:
        """Decode a requested source window without loading the entire product.

        Args:
            rows: Source row slice with a positive stride.
            columns: Source column slice with a positive stride.
            index: Only source image zero is available after layer selection.
            squeeze: Retained for source-reader compatibility.

        Returns:
            Selected physical scalar or normalized polarimetric values.
        """
        if index != 0 or (rows.step or 1) <= 0 or (columns.step or 1) <= 0:
            raise ValueError(
                "AIRSAR reads require image zero and positive strides"
            )
        values = np.array(self.array[rows, columns], dtype=np.float64)
        if self.kind == "polarimetry":
            # Signed exponent/mantissa and signed normalized matrix terms.
            # JPL integrated-processor specification, equations 27a–27j.
            total = np.ldexp(
                values[..., 1] / 254 + 1.5, values[..., 0].astype(int)
            )
            linear = values[..., 2:] / 127
            linear[..., 1:5] *= np.abs(linear[..., 1:5])
            terms = [
                total,
                *(linear[..., position] * total for position in range(8)),
            ]
            m11, m12, m13, m14, m23, m24, m33, m34, m44 = terms
            m22 = m11 - m33 - m44
            layers = (
                m11 + m22 + 2 * m12,
                m11 - m22,
                m11 + m22 - 2 * m12,
                m11,
                m12,
                m13,
                m14,
                m22,
                m23,
                m24,
                m33,
                m34,
                m44,
            )
            return layers[self.selection - 1]
        if self.kind == "elevation":
            return values * self.dem.number(7) + self.dem.number(8)
        if self.kind == "incidence":
            return values * (180 / 255)
        if self.kind == "correlation":
            return values / 255
        return values

    def metadata(self) -> AirsarMetadata:
        """Describe quantities without claiming absolute radiometric calibration."""
        return AirsarMetadata.from_mapping(
            {
                "Format": "AIRSAR TOPSAR" if self.topsar else "AIRSAR POLSAR",
                "Source file": self.path.name,
                "Values": self.value_label,
                "Projection": self.header.value(8),
                "Calibration": "Normalized compressed Stokes values; general calibration gain not applied"
                if self.kind == "polarimetry"
                else "DEM/angle/correlation units decoded; VV values remain stored amplitude",
                "Layer": f"{self.selection} of {len(self.layer_names)}",
                "Byte order": "Big endian"
                if self.sample_bytes == 2
                else "Byte encoded",
            }
        )

    def axes(self) -> dict | None:
        """Expose source-relative distances, never an invented geographic grid."""
        row = self.header.number(10, 0)
        column = self.header.number(9, 0)
        if row <= 0 or column <= 0:
            return None
        return {
            "row": {
                "label": "Along-track",
                "unit": "m",
                "origin": 0,
                "spacing": row,
            },
            "column": {
                "label": "Ground range" if self.topsar else "Slant range",
                "unit": "m",
                "origin": 0,
                "spacing": column,
            },
        }

    def raw_metadata(self) -> dict[str, list[str]]:
        """Return complete parsed ASCII blocks with original descriptors intact."""
        return {
            name: list(header.fields)
            for name, header in (
                ("Main header", self.header),
                ("Parameter header", self.parameters),
                ("Calibration header", self.calibration),
                ("DEM header", self.dem),
            )
            if header is not None
        }

    def close(self) -> None:
        """Release the mapped source file."""
        self.samples._mmap.close()
