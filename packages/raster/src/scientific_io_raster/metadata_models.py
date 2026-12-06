"""Declared product metadata with flexible vendor extension fields."""

from dataclasses import dataclass, field
from scientific_io_core.metadata import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class RasterMetadata(SummaryMetadata):
    """Interpreted Raster source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    pixel_type: str | None = field(
        default=None, metadata={"label": "Pixel type"}
    )
    """Source summary field: Pixel type."""

    band: int | None = field(default=None, metadata={"label": "Band"})
    """Source summary field: Band."""

    band_count: int | None = field(
        default=None, metadata={"label": "Band count"}
    )
    """Source summary field: Band count."""

    band_description: str | None = field(
        default=None, metadata={"label": "Band description"}
    )
    """Source summary field: Band description."""

    crs: str | None = field(default=None, metadata={"label": "CRS"})
    """Source summary field: CRS."""

    crs_definition: str | None = field(
        default=None, metadata={"label": "CRS definition"}
    )
    """Source summary field: CRS definition."""

    coordinate_system: str | None = field(
        default=None, metadata={"label": "Coordinate system"}
    )
    """Source summary field: Coordinate system."""

    coordinate_units: str | None = field(
        default=None, metadata={"label": "Coordinate units"}
    )
    """Source summary field: Coordinate units."""

    geotransform: str | None = field(
        default=None, metadata={"label": "GeoTransform"}
    )
    """Source summary field: GeoTransform."""

    bounds: str | None = field(default=None, metadata={"label": "Bounds"})
    """Source summary field: Bounds."""

    no_data: str | None = field(default=None, metadata={"label": "NoData"})
    """Source summary field: NoData."""

    band_unit: str | None = field(default=None, metadata={"label": "Band unit"})
    """Source summary field: Band unit."""

    band_scale: float | None = field(
        default=None, metadata={"label": "Band scale"}
    )
    """Source summary field: Band scale."""

    band_offset: float | None = field(
        default=None, metadata={"label": "Band offset"}
    )
    """Source summary field: Band offset."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Source summary field: Values."""

    tiled: bool | None = field(default=None, metadata={"label": "Tiled"})
    """Source summary field: Tiled."""

    storage_layout: str | None = field(
        default=None, metadata={"label": "Storage layout"}
    )
    """Source summary field: Storage layout."""

    overviews: str | None = field(default=None, metadata={"label": "Overviews"})
    """Source summary field: Overviews."""

    crs_wkt: str | None = field(default=None, metadata={"label": "CRS WKT"})
    """Source summary field: CRS WKT."""

    coordinate_notice: str | None = field(
        default=None, metadata={"label": "Coordinate notice"}
    )
    """Source summary field: Coordinate notice."""


@dataclass(frozen=True, kw_only=True, eq=False)
class TiffMetadata(SummaryMetadata):
    """Interpreted Tiff source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    pixel_type: str | None = field(
        default=None, metadata={"label": "Pixel type"}
    )
    """Source summary field: Pixel type."""

    image_selection: str | None = field(
        default=None, metadata={"label": "Image selection"}
    )
    """Source summary field: Image selection."""

    compression: str | None = field(
        default=None, metadata={"label": "Compression"}
    )
    """Source summary field: Compression."""

    bits_per_sample: str | None = field(
        default=None, metadata={"label": "Bits per sample"}
    )
    """Source summary field: Bits per sample."""

    description: str | None = field(
        default=None, metadata={"label": "Description"}
    )
    """Source summary field: Description."""

    software: str | None = field(default=None, metadata={"label": "Software"})
    """Source summary field: Software."""

    date_time: str | None = field(default=None, metadata={"label": "Date/time"})
    """Source summary field: Date/time."""
