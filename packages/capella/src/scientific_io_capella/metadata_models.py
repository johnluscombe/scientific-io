"""Declared product metadata with flexible vendor extension fields."""

from dataclasses import dataclass, field
from scientific_io_core.metadata import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class CapellaSlcMetadata(SummaryMetadata):
    """Interpreted CapellaSlc source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    container: str | None = field(default=None, metadata={"label": "Container"})
    """Source summary field: Container."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Source summary field: Values."""

    calibration: str | None = field(
        default=None, metadata={"label": "Calibration"}
    )
    """Source summary field: Calibration."""

    orientation: str | None = field(
        default=None, metadata={"label": "Orientation"}
    )
    """Source summary field: Orientation."""

    coordinate_notice: str | None = field(
        default=None, metadata={"label": "Coordinate notice"}
    )
    """Source summary field: Coordinate notice."""

    product_name: str | None = field(
        default=None, metadata={"label": "product_name"}
    )
    """Source summary field: product_name."""

    polarization: str | None = field(
        default=None, metadata={"label": "polarization"}
    )
    """Source summary field: polarization."""

    acquisition_start_utc: str | None = field(
        default=None, metadata={"label": "acquisition_start_utc"}
    )
    """Source summary field: acquisition_start_utc."""

    acquisition_end_utc: str | None = field(
        default=None, metadata={"label": "acquisition_end_utc"}
    )
    """Source summary field: acquisition_end_utc."""

    platform: str | None = field(default=None, metadata={"label": "platform"})
    """Source summary field: platform."""

    calibration_factor: str | None = field(
        default=None, metadata={"label": "calibration_factor"}
    )
    """Source summary field: calibration_factor."""

    scale_factor: str | None = field(
        default=None, metadata={"label": "scale_factor"}
    )
    """Source summary field: scale_factor."""


@dataclass(frozen=True, kw_only=True, eq=False)
class CapellaDetectedMetadata(SummaryMetadata):
    """Interpreted CapellaDetected source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    product_type: str | None = field(
        default=None, metadata={"label": "Product type"}
    )
    """Source summary field: Product type."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Source summary field: Values."""

    calibration: str | None = field(
        default=None, metadata={"label": "Calibration"}
    )
    """Source summary field: Calibration."""

    geometry: str | None = field(default=None, metadata={"label": "Geometry"})
    """Source summary field: Geometry."""

    orientation: str | None = field(
        default=None, metadata={"label": "Orientation"}
    )
    """Source summary field: Orientation."""

    satellite: str | None = field(default=None, metadata={"label": "satellite"})
    """Source summary field: satellite."""

    platform: str | None = field(default=None, metadata={"label": "platform"})
    """Source summary field: platform."""

    product_name: str | None = field(
        default=None, metadata={"label": "product_name"}
    )
    """Source summary field: product_name."""

    polarization: str | None = field(
        default=None, metadata={"label": "polarization"}
    )
    """Source summary field: polarization."""

    start_timestamp: str | None = field(
        default=None, metadata={"label": "start_timestamp"}
    )
    """Source summary field: start_timestamp."""

    stop_timestamp: str | None = field(
        default=None, metadata={"label": "stop_timestamp"}
    )
    """Source summary field: stop_timestamp."""

    pixel_spacing_row: str | None = field(
        default=None, metadata={"label": "pixel_spacing_row"}
    )
    """Source summary field: pixel_spacing_row."""

    pixel_spacing_column: str | None = field(
        default=None, metadata={"label": "pixel_spacing_column"}
    )
    """Source summary field: pixel_spacing_column."""

    scale_factor: str | None = field(
        default=None, metadata={"label": "scale_factor"}
    )
    """Source summary field: scale_factor."""

    radiometry: str | None = field(
        default=None, metadata={"label": "radiometry"}
    )
    """Source summary field: radiometry."""

    source_calibration: str | None = field(
        default=None, metadata={"label": "calibration"}
    )
    """Source summary field: calibration."""

    image_geometry: str | None = field(
        default=None, metadata={"label": "image_geometry"}
    )
    """Source summary field: image_geometry."""

    azimuth_looks: str | None = field(
        default=None, metadata={"label": "azimuth_looks"}
    )
    """Source summary field: azimuth_looks."""

    range_looks: str | None = field(
        default=None, metadata={"label": "range_looks"}
    )
    """Source summary field: range_looks."""

    enl: str | None = field(default=None, metadata={"label": "enl"})
    """Source summary field: enl."""
