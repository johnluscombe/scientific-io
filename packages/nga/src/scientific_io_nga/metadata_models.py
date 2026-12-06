"""Declared product metadata with flexible vendor extension fields."""

from dataclasses import dataclass, field
from scientific_io_core.metadata import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class SicdMetadata(SummaryMetadata):
    """Interpreted Sicd source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    preview: str | None = field(default=None, metadata={"label": "Preview"})
    """Source summary field: Preview."""

    collector: str | None = field(default=None, metadata={"label": "Collector"})
    """Source summary field: Collector."""

    collection: str | None = field(
        default=None, metadata={"label": "Collection"}
    )
    """Source summary field: Collection."""

    classification: str | None = field(
        default=None, metadata={"label": "Classification"}
    )
    """Source summary field: Classification."""

    radar_mode: str | None = field(
        default=None, metadata={"label": "Radar mode"}
    )
    """Source summary field: Radar mode."""

    collection_time_utc: str | None = field(
        default=None, metadata={"label": "Collection time (UTC)"}
    )
    """Source summary field: Collection time (UTC)."""

    duration_seconds: str | None = field(
        default=None, metadata={"label": "Duration (seconds)"}
    )
    """Source summary field: Duration (seconds)."""

    pixel_type: str | None = field(
        default=None, metadata={"label": "Pixel type"}
    )
    """Source summary field: Pixel type."""

    image_formation_algorithm: str | None = field(
        default=None, metadata={"label": "Image formation algorithm"}
    )
    """Source summary field: Image formation algorithm."""

    image_formation_application: str | None = field(
        default=None, metadata={"label": "Image formation application"}
    )
    """Source summary field: Image formation application."""

    image_plane: str | None = field(
        default=None, metadata={"label": "Image plane"}
    )
    """Source summary field: Image plane."""

    grid_type: str | None = field(default=None, metadata={"label": "Grid type"})
    """Source summary field: Grid type."""

    row_spacing_m: str | None = field(
        default=None, metadata={"label": "Row spacing (m)"}
    )
    """Source summary field: Row spacing (m)."""

    column_spacing_m: str | None = field(
        default=None, metadata={"label": "Column spacing (m)"}
    )
    """Source summary field: Column spacing (m)."""

    polarization: str | None = field(
        default=None, metadata={"label": "Polarization"}
    )
    """Source summary field: Polarization."""

    side_of_track: str | None = field(
        default=None, metadata={"label": "Side of track"}
    )
    """Source summary field: Side of track."""

    grazing_angle_degrees: str | None = field(
        default=None, metadata={"label": "Grazing angle (degrees)"}
    )
    """Source summary field: Grazing angle (degrees)."""


@dataclass(frozen=True, kw_only=True, eq=False)
class SiddMetadata(SummaryMetadata):
    """Interpreted Sidd source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    image_selection: str | None = field(
        default=None, metadata={"label": "Image selection"}
    )
    """Source summary field: Image selection."""

    product: str | None = field(default=None, metadata={"label": "Product"})
    """Source summary field: Product."""

    product_class: str | None = field(
        default=None, metadata={"label": "Product class"}
    )
    """Source summary field: Product class."""

    classification: str | None = field(
        default=None, metadata={"label": "Classification"}
    )
    """Source summary field: Classification."""

    pixel_type: str | None = field(
        default=None, metadata={"label": "Pixel type"}
    )
    """Source summary field: Pixel type."""

    row_spacing_m: str | None = field(
        default=None, metadata={"label": "Row spacing (m)"}
    )
    """Source summary field: Row spacing (m)."""

    column_spacing_m: str | None = field(
        default=None, metadata={"label": "Column spacing (m)"}
    )
    """Source summary field: Column spacing (m)."""

    projection: str | None = field(
        default=None, metadata={"label": "Projection"}
    )
    """Source summary field: Projection."""

    sensor: str | None = field(default=None, metadata={"label": "Sensor"})
    """Source summary field: Sensor."""

    collection_time_utc: str | None = field(
        default=None, metadata={"label": "Collection time (UTC)"}
    )
    """Source summary field: Collection time (UTC)."""

    duration_seconds: str | None = field(
        default=None, metadata={"label": "Duration (seconds)"}
    )
    """Source summary field: Duration (seconds)."""


@dataclass(frozen=True, kw_only=True, eq=False)
class CphdMetadata(SummaryMetadata):
    """Interpreted Cphd source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    preview_data: str | None = field(
        default=None, metadata={"label": "Preview data"}
    )
    """Source summary field: Preview data."""

    collector: str | None = field(default=None, metadata={"label": "Collector"})
    """Source summary field: Collector."""

    collection_type: str | None = field(
        default=None, metadata={"label": "Collection type"}
    )
    """Source summary field: Collection type."""

    illuminator: str | None = field(
        default=None, metadata={"label": "Illuminator"}
    )
    """Source summary field: Illuminator."""

    collection: str | None = field(
        default=None, metadata={"label": "Collection"}
    )
    """Source summary field: Collection."""

    classification: str | None = field(
        default=None, metadata={"label": "Classification"}
    )
    """Source summary field: Classification."""

    domain: str | None = field(default=None, metadata={"label": "Domain"})
    """Source summary field: Domain."""

    signal_format: str | None = field(
        default=None, metadata={"label": "Signal format"}
    )
    """Source summary field: Signal format."""

    channels: str | None = field(default=None, metadata={"label": "Channels"})
    """Source summary field: Channels."""

    channel: str | None = field(default=None, metadata={"label": "Channel"})
    """Source summary field: Channel."""

    signal_compression: str | None = field(
        default=None, metadata={"label": "Signal compression"}
    )
    """Source summary field: Signal compression."""

    cphd_version: str | None = field(
        default=None, metadata={"label": "CPHD version"}
    )
    """Source summary field: CPHD version."""

    vector_coordinate_choices: str | None = field(
        default=None, metadata={"label": "Vector coordinate choices"}
    )
    """Source summary field: Vector coordinate choices."""


@dataclass(frozen=True, kw_only=True, eq=False)
class CrsdMetadata(SummaryMetadata):
    """Interpreted Crsd source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    crsd_version: str | None = field(
        default=None, metadata={"label": "CRSD version"}
    )
    """Source summary field: CRSD version."""

    product_type: str | None = field(
        default=None, metadata={"label": "Product type"}
    )
    """Source summary field: Product type."""

    preview_data: str | None = field(
        default=None, metadata={"label": "Preview data"}
    )
    """Source summary field: Preview data."""

    channel: str | None = field(default=None, metadata={"label": "Channel"})
    """Source summary field: Channel."""

    channels: int | None = field(default=None, metadata={"label": "Channels"})
    """Source summary field: Channels."""

    signal_format: str | None = field(
        default=None, metadata={"label": "Signal format"}
    )
    """Source summary field: Signal format."""

    sample_values: str | None = field(
        default=None, metadata={"label": "Sample values"}
    )
    """Source summary field: Sample values."""

    product: str | None = field(default=None, metadata={"label": "Product"})
    """Source summary field: Product."""

    classification: str | None = field(
        default=None, metadata={"label": "Classification"}
    )
    """Source summary field: Classification."""

    receive_sensor: str | None = field(
        default=None, metadata={"label": "Receive sensor"}
    )
    """Source summary field: Receive sensor."""

    transmit_sensor: str | None = field(
        default=None, metadata={"label": "Transmit sensor"}
    )
    """Source summary field: Transmit sensor."""

    collection_time_utc: str | None = field(
        default=None, metadata={"label": "Collection time (UTC)"}
    )
    """Source summary field: Collection time (UTC)."""
