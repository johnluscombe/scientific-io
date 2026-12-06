"""General dataset access for a selected raster measurement."""

from scientific_io_core.types import DatasetDescriptor, Samples


class RasterDatasetMixin:
    """Expose a two-dimensional reader through the general dataset interface."""

    def datasets(self) -> tuple[DatasetDescriptor, ...]:
        """Return the selected source measurement without decoding samples."""
        source = (
            self.dataset if hasattr(self, "dataset") else self.raster.dataset
        )
        band = self.band if hasattr(self, "band") else self.raster.band
        return (
            DatasetDescriptor(
                id="measurement",
                name=source.descriptions[band - 1] or "Measurement",
                shape=(source.height, source.width),
                dtype=source.dtypes[band - 1],
                dimensions=("row", "column"),
                unit=source.units[band - 1] or None,
            ),
        )

    def read_dataset(
        self, dataset_id: str, selection: tuple[slice, ...]
    ) -> Samples:
        """Read a bounded two-dimensional measurement selection.

        Args:
            dataset_id: Measurement identifier from datasets().
            selection: Row and column slices with positive strides.

        Returns:
            Source values in original order, with invalid samples represented by NaN.
        """
        if dataset_id != "measurement":
            raise KeyError(f"Unknown dataset: {dataset_id}")
        if len(selection) != 2 or any(
            not isinstance(item, slice) for item in selection
        ):
            raise ValueError(
                "A raster selection requires row and column slices"
            )
        return self.read(*selection)

    def __enter__(self):
        """Return this owned reader for a context-managed operation."""
        return self

    def __exit__(self, *_exception):
        """Release the source even when an operation raises an exception."""
        self.close()
