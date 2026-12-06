"""Recognize NISAR mission containers from embedded identity."""

from __future__ import annotations
from scientific_io_core.types import PathInput


def matches(file_path: PathInput) -> bool:
    """Recognize this family's identity without reading image sample arrays.

    Args:
        file_path: Local source product or main annotation.
    """

    from .nisar import local, scalar
    import h5py

    with h5py.File(file_path, "r") as source:
        return any(
            isinstance(
                group := local(source, f"science/{instrument}/identification"),
                h5py.Group,
            )
            and scalar(group, "missionId") == "NISAR"
            for instrument in ("LSAR", "SSAR")
        )
