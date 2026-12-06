"""PVP-backed time, viewing-angle and sample coordinates retain their true domain."""

from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import numpy as np
from scientific_io_nga.cphd import CphdChannelReader
from scientific_io_nga.cphd_vector_axes import vector_options


def make_reader(fields, count=3, collection="BISTATIC"):
    def read_pvp(field, channel, section=None):
        value = fields.get(field)
        return value if value is None or section is None else value[section]

    return NS(
        cphd_meta=NS(
            Data=NS(Channels=None),
            Global=NS(DomainType="FX"),
            CollectionID=NS(CollectType=collection),
        ),
        cphd_details=NS(cphd_version="1.1.0"),
        get_data_size_as_tuple=lambda: ((count, 4),),
        read_pvp_variable=read_pvp,
        close=lambda: None,
    )


class VectorTests(unittest.TestCase):
    def test_geometry_exposes_bistatic_angles_in_the_scene_reference_frame(
        self,
    ):
        reference = np.tile([6378137.0, 0.0, 0.0], (3, 1))
        fields = {
            "TxTime": np.array([10.0, 11.0, 13.0]),
            "RcvTime": np.array([12.0, 13.0, 15.0]),
            "SRPPos": reference,
            "TxPos": reference
            + [[1000, 100, 200], [1000, 200, 200], [1000, 300, 200]],
            "RcvPos": reference
            + [[1000, -100, 200], [1000, -200, 200], [1000, -300, 200]],
            "SC0": np.full(3, 1e9),
            "SCSS": np.full(3, 1e6),
        }
        reader = CphdChannelReader(make_reader(fields), 1)
        try:
            options = {
                option["id"]: option["axis"]
                for option in reader.vector_coordinate_options()
            }
            self.assertEqual(options["transmit-time"]["values"], [0, 1, 3])
            self.assertIn("transmit-azimuth", options)
            self.assertIn("receive-elevation", options)
            self.assertIn("bistatic-angle", options)
            self.assertEqual(reader.axes()["column"]["unit"], "GHz")
            coordinates = {
                entry["axisId"]: entry["value"]
                for entry in reader.pixel_coordinates(2, 3)
            }
            self.assertEqual(coordinates["transmit-time"], 3)
            self.assertAlmostEqual(coordinates["sample"], 1.003)
            self.assertEqual(reader.channel_names, ["Channel 1"])
        finally:
            reader.close()
        # A nadir view has elevation but no well-defined azimuth.
        fields["TxPos"] = reference + [1000, 0, 0]
        ids = [
            option["id"] for option in vector_options(make_reader(fields), 0, 3)
        ]
        self.assertIn("transmit-elevation", ids)
        self.assertNotIn("transmit-azimuth", ids)

    def test_sample_mapping_falls_back_when_vectors_disagree_or_pvps_are_missing(
        self,
    ):
        for origins, spacings in (
            ([1e9, 1e9 + 1, 1e9], [1e6] * 3),
            ([1e9] * 3, [1e6, 2e6, 1e6]),
            (None, None),
        ):
            fields = {
                "SC0": np.array(origins) if origins else None,
                "SCSS": np.array(spacings) if spacings else None,
            }
            reader = CphdChannelReader(make_reader(fields), 1)
            self.assertEqual(reader.axes()["column"]["unit"], "pixel")
            self.assertIs(reader.axes(), reader.axes())
            reader.close()
        reader = CphdChannelReader(
            make_reader({"TxTime": np.array([0.0, 1.0, 2.0])}), 1
        )
        with patch(
            "scientific_io_nga.cphd_vector_axes.MAX_COORDINATE_VALUES", 2
        ):
            self.assertIn(
                "Large channel", reader.metadata()["Vector coordinate choices"]
            )
            self.assertEqual(
                reader.vector_coordinate_options()[0]["axis"]["spacing"], 1
            )
        with self.assertRaisesRegex(ValueError, "channel"):
            CphdChannelReader(make_reader({}), True)

    def test_large_regular_coordinates_are_verified_without_a_full_table(self):
        reader = make_reader(
            {"TxTime": np.arange(5.0), "RcvTime": np.arange(5.0) + 3}, count=5
        )
        with patch(
            "scientific_io_nga.cphd_vector_axes.MAX_COORDINATE_VALUES", 2
        ):
            options = vector_options(reader, 0, 5)
        self.assertEqual(len(options), 2)
        self.assertEqual(options[0]["axis"]["origin"], 0)
        self.assertNotIn("values", options[0]["axis"])
