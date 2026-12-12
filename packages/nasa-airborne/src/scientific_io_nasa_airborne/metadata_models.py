"""Declared product metadata with flexible vendor extension fields."""

from dataclasses import dataclass, field
from scientific_io_core.metadata import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class UavsarMetadata(SummaryMetadata):
    """Interpreted Uavsar source metadata without display processing."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """Source summary field: Format."""

    polarization_term: str | None = field(
        default=None, metadata={"label": "Polarization / term"}
    )
    """Source summary field: Polarization / term."""

    source_file: str | None = field(
        default=None, metadata={"label": "Source file"}
    )
    """Source summary field: Source file."""

    annotation: str | None = field(
        default=None, metadata={"label": "Annotation"}
    )
    """Source summary field: Annotation."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Source summary field: Values."""

    calibration: str | None = field(
        default=None, metadata={"label": "Calibration"}
    )
    """Source summary field: Calibration."""

    byte_order: str | None = field(
        default=None, metadata={"label": "Byte order"}
    )
    """Source summary field: Byte order."""

    layer: str | None = field(default=None, metadata={"label": "Layer"})
    """Source summary field: Layer."""

    power_interpretation: str | None = field(
        default=None, metadata={"label": "Power interpretation"}
    )
    """Source summary field: Power interpretation."""

    site_description: str | None = field(
        default=None, metadata={"label": "site description"}
    )
    """Source summary field: site description."""

    acquisition_mode: str | None = field(
        default=None, metadata={"label": "acquisition mode"}
    )
    """Source summary field: acquisition mode."""

    date_of_acquisition: str | None = field(
        default=None, metadata={"label": "date of acquisition"}
    )
    """Source summary field: date of acquisition."""

    look_direction: str | None = field(
        default=None, metadata={"label": "look direction"}
    )
    """Source summary field: look direction."""

    center_wavelength: str | None = field(
        default=None, metadata={"label": "center wavelength"}
    )
    """Source summary field: center wavelength."""

    slc_data_units: str | None = field(
        default=None, metadata={"label": "slc data units"}
    )
    """Source summary field: slc data units."""

    mlc_data_units: str | None = field(
        default=None, metadata={"label": "mlc data units"}
    )
    """Source summary field: mlc data units."""

    grd_data_units: str | None = field(
        default=None, metadata={"label": "grd data units"}
    )
    """Source summary field: grd data units."""

    cross_talk_removed: str | None = field(
        default=None, metadata={"label": "cross talk removed"}
    )
    """Source summary field: cross talk removed."""

    phase_calibration_applied: str | None = field(
        default=None, metadata={"label": "phase calibration applied"}
    )
    """Source summary field: phase calibration applied."""

    area_normalized: str | None = field(
        default=None, metadata={"label": "area normalized"}
    )
    """Source summary field: area normalized."""

    processor_version_number: str | None = field(
        default=None, metadata={"label": "processor version number"}
    )
    """Source summary field: processor version number."""


@dataclass(frozen=True, kw_only=True, eq=False)
class AirsarMetadata(SummaryMetadata):
    """AIRSAR quantity descriptions with original header extensions."""

    format_name: str | None = field(default=None, metadata={"label": "Format"})
    """POLSAR or integrated TOPSAR source family."""

    value_description: str | None = field(
        default=None, metadata={"label": "Values"}
    )
    """Selected normalized power, Stokes element, or scalar quantity."""

    source_file: str | None = field(
        default=None, metadata={"label": "Source file"}
    )
    """Original source product filename."""
