# scientific-io-nga

SICD/SIDD image access and CPHD/CRSD phase-history source access through SarPy,
SARkit and format-specific adapters. The package also supplies source metadata,
coordinate interpretation and supported native operations. It does not form SAR
images or provide a display-processing pipeline.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_nga-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Read SICD samples and a typed summary

```python
from scientific_io_nga.sicd import image_metadata, open_reader

reader = open_reader("image.sicd")
try:
    print(reader.get_data_size_as_tuple())
    values = reader.read(slice(0, 16), slice(0, 32), index=0)
    summary = image_metadata(reader.get_sicds_as_tuple()[0])
    print(values.shape)
    print(summary.to_dict())
finally:
    reader.close()
```

SICD/SIDD readers retain native SarPy metadata methods. They do not acquire a
universal scientific-io `metadata()` method. Open a SIDD through
`scientific_io_nga.sidd.open_reader(scientific_io_nga.sidd.read_details(path))`;
`sidd_metadata` interprets one native SIDD metadata record.

## Read a selected CPHD channel

```python
from scientific_io_nga.cphd import open_reader

reader = open_reader("phase-history.cphd", channel=1)
try:
    print(reader.get_data_size_as_tuple())
    values = reader.read(slice(0, 4), slice(0, 8))
    print(values.shape)
    print(reader.metadata())
    print(reader.axes())
finally:
    reader.close()
```

`channel` is one-based. The returned matrix view selects that channel. Supported
product-defined lossless stream identifiers include GZIP, ZLIB, raw DEFLATE,
BZIP2, XZ/LZMA and recognized aliases; arbitrary vendor codecs remain unsupported.
Decompression may use temporary decoded storage. Phase-history values and
frequency/time/PVP coordinates must not be described as a formed image.

## Scope and native operations

`scientific_io_nga.family(path)` identifies a recognized family.
`scientific_io_nga.crsd.CrsdReader(path)` exposes the first supported uncompressed
receive channel, not arbitrary compressed/multi-channel CRSD coverage.

Typed summary classes are `SicdMetadata`, `SiddMetadata`, `CphdMetadata` and
`CrsdMetadata`; summary helpers and native decoder accessors are family-specific.
SICD metadata contains available radiometric context, but opening a source does
not imply every requested calibrated quantity exists. Native SIDD cropping
currently requires a plane-projected product. Decoder support and synthetic
fixtures do not establish specification completeness. See [reader APIs](../../docs/readers.md).
