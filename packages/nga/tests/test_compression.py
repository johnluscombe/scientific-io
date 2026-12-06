"""Lossless codec round trips reject truncated, trailing and oversized streams."""

import bz2
import gzip
import lzma
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib

from scientific_io_nga.cphd_compression import decompress_signal, signal_decoder


def raw_deflate(values):
    compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
    return compressor.compress(values) + compressor.flush()


class CompressionTests(unittest.TestCase):
    def test_supported_codecs_stream_exact_samples_across_small_blocks(self):
        values = bytes(range(256)) * 50
        encoders = {
            "GZIP": gzip.compress,
            "ZLIB": zlib.compress,
            "DEFLATE": raw_deflate,
            "BZIP2": bz2.compress,
            "XZ": lzma.compress,
        }
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "channel.bin"
            for codec, encode in encoders.items():
                compressed = encode(values)
                source.write_bytes(b"HEAD" + compressed + b"outside channel")
                with (
                    self.subTest(codec=codec),
                    patch(
                        "scientific_io_nga.cphd_compression.DECODE_BLOCK_BYTES",
                        17,
                    ),
                ):
                    with decompress_signal(
                        source, 4, len(compressed), len(values), codec
                    ) as result:
                        self.assertEqual(result.read(), values)
                    self.assertTrue(result.closed)
        for alias in ("gz", "raw-deflate", "bz2", "lzma"):
            self.assertFalse(signal_decoder(alias).eof)
        with self.assertRaisesRegex(ValueError, "Unsupported CPHD"):
            signal_decoder("vendor-codec")

    def test_invalid_sizes_and_stream_boundaries_are_not_accepted(self):
        values = b"sample" * 20
        compressed = zlib.compress(values)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "channel.bin"
            for payload, declared, expected, message in (
                (
                    compressed[:-1],
                    len(compressed) - 1,
                    len(values),
                    "Truncated.*stream",
                ),
                (
                    compressed + b"extra",
                    len(compressed) + 5,
                    len(values),
                    "Trailing",
                ),
                (compressed, len(compressed) + 1, len(values), "Trailing"),
                (compressed, len(compressed), len(values) - 1, "exceeds"),
                (
                    compressed,
                    len(compressed),
                    len(values) + 1,
                    "does not match",
                ),
            ):
                source.write_bytes(payload)
                with (
                    self.subTest(message=message),
                    self.assertRaisesRegex(ValueError, message),
                ):
                    decompress_signal(source, 0, declared, expected, "ZLIB")
