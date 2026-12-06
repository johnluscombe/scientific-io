"""Reader errors that applications can translate into their own terminology."""


class SourcePixelLimitError(ValueError):
    """The product exceeds the caller-selected total source pixel limit."""
