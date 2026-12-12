# scientific-io-capella

Native Capella TIFF recognition and source access for complex SLC and detected
GEC/GEO measurements. Depends on the coordinated core and Raster distributions;
it does not add Nova or Spectra dependencies.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_capella-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Recognize and read a product

```python
from scientific_io_capella import open_tiff, probe_tiff

print(probe_tiff("measurement.tif"))
reader = open_tiff("measurement.tif", max_pixels=0)
if reader is None:
    raise ValueError("Not a recognized native Capella TIFF")

try:
    print(reader.datasets())
    values = reader.read_dataset(
        "measurement", (slice(0, 16), slice(0, 32))
    )
    print(values.shape)
    print(reader.metadata())
    print(reader.axes())
finally:
    reader.close()
```

`probe_tiff` recognizes identity; `open_tiff` returns `None` for an ordinary
unrecognized raster. Malformed recognized products may raise decoder/validation
errors. Both calls are distinct from decoding a full measurement array.

## Values, metadata and limits

SLC reads retain complex source interpretation; GEC/GEO reads retain detected
values. Vendor radiometric factors are not applied. Current mask-aware numerical
arrays use float64/complex128, with stored dtype available in the descriptor.
The pixel cap is disabled by zero; requested output arrays still allocate memory.

`CapellaSlcMetadata` and `CapellaDetectedMetadata` are typed summaries.
`raw_metadata(path)` exposes fuller source metadata; host adapters own final
transport conversion. Coordinates are exposed only when the reader can interpret
them conservatively. This package recognizes supported native TIFF layouts,
not every Capella delivery variant. See [reader boundaries](../../docs/readers.md).
