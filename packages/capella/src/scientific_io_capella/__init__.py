"""Native Capella SLC and GEC/GEO readers independent of any GUI host."""

from .metadata import raw_metadata
from .reader import open_tiff, probe_tiff

__all__ = ["open_tiff", "probe_tiff", "raw_metadata"]

from .metadata_models import CapellaSlcMetadata, CapellaDetectedMetadata

__all__ += ["CapellaSlcMetadata", "CapellaDetectedMetadata"]
