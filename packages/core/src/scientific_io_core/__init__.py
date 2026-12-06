"""Application-independent scientific dataset contracts."""

from .types import DatasetDescriptor, DatasetReader

__all__ = ["DatasetDescriptor", "DatasetReader"]

from .metadata import MetadataModel, SummaryMetadata

__all__ += ["MetadataModel", "SummaryMetadata"]
