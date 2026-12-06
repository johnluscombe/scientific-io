"""Declared product metadata with flexible vendor extension fields."""

from dataclasses import dataclass, field
from scientific_io_core.metadata import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class NisarMetadata(SummaryMetadata):
    """Interpreted Nisar source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    instrument: str | None = field(
        default=None, metadata={"label": "Instrument"}
    )
    """Source summary field: Instrument."""

    frequency: str | None = field(default=None, metadata={"label": "Frequency"})
    """Source summary field: Frequency."""

    polarization_term: str | None = field(
        default=None, metadata={"label": "Polarization / term"}
    )
    """Source summary field: Polarization / term."""

    layer_selection: str | None = field(
        default=None, metadata={"label": "Layer selection"}
    )
    """Source summary field: Layer selection."""

    dataset: str | None = field(default=None, metadata={"label": "Dataset"})
    """Source summary field: Dataset."""

    pixel_type: str | None = field(
        default=None, metadata={"label": "Pixel type"}
    )
    """Source summary field: Pixel type."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Source summary field: Values."""

    coordinates: str | None = field(
        default=None, metadata={"label": "Coordinates"}
    )
    """Source summary field: Coordinates."""

    masking: str | None = field(default=None, metadata={"label": "Masking"})
    """Source summary field: Masking."""

    native_crop: str | None = field(
        default=None, metadata={"label": "Native crop"}
    )
    """Source summary field: Native crop."""

    layer: str | None = field(default=None, metadata={"label": "Layer"})
    """Source summary field: Layer."""

    polarization: str | None = field(
        default=None, metadata={"label": "Polarization"}
    )
    """Source summary field: Polarization."""

    grid_group: str | None = field(
        default=None, metadata={"label": "Grid group"}
    )
    """Source summary field: Grid group."""

    corrections: str | None = field(
        default=None, metadata={"label": "Corrections"}
    )
    """Source summary field: Corrections."""

    category_interpretation: str | None = field(
        default=None, metadata={"label": "Category interpretation"}
    )
    """Source summary field: Category interpretation."""

    stored_units: str | None = field(
        default=None, metadata={"label": "Stored units"}
    )
    """Source summary field: Stored units."""

    offset_estimation_layer: str | None = field(
        default=None, metadata={"label": "Offset estimation layer"}
    )
    """Source summary field: Offset estimation layer."""

    offset_interpretation: str | None = field(
        default=None, metadata={"label": "Offset interpretation"}
    )
    """Source summary field: Offset interpretation."""

    product_type: str | None = field(
        default=None, metadata={"label": "Product type"}
    )
    """Source summary field: Product type."""

    product_version: str | None = field(
        default=None, metadata={"label": "Product version"}
    )
    """Source summary field: Product version."""

    product_specification_version: str | None = field(
        default=None, metadata={"label": "Product specification version"}
    )
    """Source summary field: Product specification version."""

    absolute_orbit_number: str | None = field(
        default=None, metadata={"label": "Absolute orbit number"}
    )
    """Source summary field: Absolute orbit number."""

    track_number: str | None = field(
        default=None, metadata={"label": "Track number"}
    )
    """Source summary field: Track number."""

    frame_number: str | None = field(
        default=None, metadata={"label": "Frame number"}
    )
    """Source summary field: Frame number."""

    orbit_direction: str | None = field(
        default=None, metadata={"label": "Orbit direction"}
    )
    """Source summary field: Orbit direction."""

    look_direction: str | None = field(
        default=None, metadata={"label": "Look direction"}
    )
    """Source summary field: Look direction."""

    reference_acquisition_start_utc: str | None = field(
        default=None, metadata={"label": "Reference acquisition start (UTC)"}
    )
    """Source summary field: Reference acquisition start (UTC)."""

    reference_acquisition_end_utc: str | None = field(
        default=None, metadata={"label": "Reference acquisition end (UTC)"}
    )
    """Source summary field: Reference acquisition end (UTC)."""

    secondary_acquisition_start_utc: str | None = field(
        default=None, metadata={"label": "Secondary acquisition start (UTC)"}
    )
    """Source summary field: Secondary acquisition start (UTC)."""

    secondary_acquisition_end_utc: str | None = field(
        default=None, metadata={"label": "Secondary acquisition end (UTC)"}
    )
    """Source summary field: Secondary acquisition end (UTC)."""

    acquisition_start_utc: str | None = field(
        default=None, metadata={"label": "Acquisition start (UTC)"}
    )
    """Source summary field: Acquisition start (UTC)."""

    acquisition_end_utc: str | None = field(
        default=None, metadata={"label": "Acquisition end (UTC)"}
    )
    """Source summary field: Acquisition end (UTC)."""

    epsg: str | None = field(default=None, metadata={"label": "EPSG"})
    """Source summary field: EPSG."""

    time_reference: str | None = field(
        default=None, metadata={"label": "Time reference"}
    )
    """Source summary field: Time reference."""

    layer_scope: str | None = field(
        default=None, metadata={"label": "Layer scope"}
    )
    """Source summary field: Layer scope."""

    complex_quantity: str | None = field(
        default=None, metadata={"label": "Complex quantity"}
    )
    """Source summary field: Complex quantity."""

    scaling_interpretation: str | None = field(
        default=None, metadata={"label": "Scaling interpretation"}
    )
    """Source summary field: Scaling interpretation."""
