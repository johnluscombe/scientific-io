"""Metadata records preserve source extensions and serialization semantics."""

from dataclasses import FrozenInstanceError, dataclass, field
import json
import unittest

from scientific_io_core import SummaryMetadata


@dataclass(frozen=True, kw_only=True, eq=False)
class ExampleMetadata(SummaryMetadata):
    title: str | None = field(default=None, metadata={"label": "Title"})
    optional: str | None = field(default=None, metadata={"label": "Optional"})


class MetadataTests(unittest.TestCase):
    def test_named_fields_extensions_and_explicit_nulls_round_trip(self):
        source = {"Title": "Example", "Optional": None, "Vendor": {"mode": 2}}
        metadata = ExampleMetadata.from_mapping(source)
        self.assertEqual(metadata.title, "Example")
        self.assertEqual(metadata.extra_fields["Vendor"], {"mode": 2})
        self.assertEqual(json.loads(json.dumps(metadata.to_dict())), source)
        self.assertEqual(dict(metadata), source)
        self.assertEqual(metadata, source)
        self.assertEqual(len(metadata), 3)
        self.assertNotIn("Optional", ExampleMetadata(title="Example"))

    def test_record_and_extension_mapping_are_read_only(self):
        source = {"Vendor": 1}
        metadata = ExampleMetadata(extra_fields=source)
        source["Vendor"] = 2
        self.assertEqual(metadata["Vendor"], 1)
        with self.assertRaises(FrozenInstanceError):
            metadata.title = "Changed"
        with self.assertRaises(TypeError):
            metadata.extra_fields["Vendor"] = 3
        exported = metadata.to_dict()
        exported["Vendor"] = 4
        self.assertEqual(metadata["Vendor"], 1)
        with self.assertRaises(KeyError):
            metadata["Missing"]
