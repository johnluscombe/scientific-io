"""Product metadata records with explicit dictionary serialization boundaries."""

from __future__ import annotations

from abc import abstractmethod
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field, fields
from types import MappingProxyType
from typing import Any, Self


class MetadataModel(Mapping[str, Any]):
    """Expose named metadata through a read-only, legacy-compatible mapping."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Return a display/JSON dictionary without changing the source record."""
        ...

    def __getitem__(self, key: str) -> Any:
        """Read a legacy display field.

        Args:
            key: Original human-readable metadata label.

        Returns:
            The field value, raising KeyError for an absent label.
        """
        return self.to_dict()[key]

    def __iter__(self) -> Iterator[str]:
        """Iterate the original display labels in serialization order."""
        return iter(self.to_dict())

    def __len__(self) -> int:
        """Return the number of available display fields."""
        return len(self.to_dict())


@dataclass(frozen=True, kw_only=True, eq=False)
class SummaryMetadata(MetadataModel):
    """Base for product summaries with declared fields and vendor extensions."""

    extra_fields: Mapping[str, Any] = field(default_factory=dict, repr=False)
    """Additional source fields that do not belong to the declared summary schema."""

    _present_fields: frozenset[str] = field(
        default_factory=frozenset, init=False, repr=False
    )
    """Labels explicitly present in the source, including intentional nulls."""

    def __post_init__(self) -> None:
        """Own and protect the extension mapping from top-level mutation."""
        object.__setattr__(
            self, "extra_fields", MappingProxyType(dict(self.extra_fields))
        )

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> Self:
        """Bind source summary fields to the product's declared attributes.

        Args:
            values: Interpreted source fields using their original display labels.

        Returns:
            An immutable record retaining additional and explicitly null fields.
        """
        labels = {
            item.metadata["label"]: item.name
            for item in fields(cls)
            if "label" in item.metadata
        }
        instance = cls(
            **{
                labels[key]: value
                for key, value in values.items()
                if key in labels
            },
            extra_fields={
                key: value for key, value in values.items() if key not in labels
            },
        )
        object.__setattr__(instance, "_present_fields", frozenset(values))
        return instance

    def to_dict(self) -> dict[str, Any]:
        """Restore display labels, omitting unavailable optional attributes."""
        result = {}
        for item in fields(self):
            label = item.metadata.get("label")
            if label is None:
                continue
            value = getattr(self, item.name)
            if value is not None or label in self._present_fields:
                result[label] = value
        result.update(self.extra_fields)
        return result
