"""Recognize NGA containers independently of any application plugin."""

from __future__ import annotations

from pathlib import Path
from scientific_io_core.types import PathInput


def matches_sicd(file_path: PathInput) -> bool:
    """Recognize this family's identity without reading image sample arrays.

    Args:
        file_path: Local source product or main annotation.
    """

    if Path(file_path).suffix.lower() not in (".sicd", ".nitf", ".ntf"):
        return False
    from sarpy.io.product.sidd import SIDDDetails
    from sarpy.io.general.base import SarpyIOError

    try:
        SIDDDetails(str(file_path))
        return False
    except (SarpyIOError, ValueError):
        return True


def matches_sidd(file_path: PathInput) -> bool:
    """Recognize this family's identity without reading image sample arrays.

    Args:
        file_path: Local source product or main annotation.
    """

    if Path(file_path).suffix.lower() not in (".sidd", ".nitf", ".ntf"):
        return False
    from . import sidd
    from sarpy.io.general.base import SarpyIOError

    try:
        sidd.read_details(file_path)
        return True
    except (SarpyIOError, ValueError):
        return False


def family(file_path: PathInput) -> str | None:
    """Identify a supported NGA container without reading sample arrays.

    Args:
        file_path: Local source container to inspect.

    Returns:
        Recognized product kind, or None for another format.
    """
    with open(file_path, "rb") as source:
        magic = source.read(9)
    if magic.startswith(b"CPHD"):
        return "cphd"
    if magic.startswith(b"CRSD"):
        return "crsd"
    if magic.startswith(b"NITF"):
        if matches_sidd(file_path):
            return "sidd"
        from sarpy.io.complex.sicd import SICDDetails
        from sarpy.io.general.base import SarpyIOError

        try:
            details = SICDDetails(str(file_path))
            details.close()
            return "sicd"
        except (SarpyIOError, ValueError):
            return None
    return None
