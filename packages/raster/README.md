# scientific-io-raster

Selected-source access for TIFF/BigTIFF, GeoTIFF, ENVI and JPEG 2000. Rasterio/GDAL
and Pillow provide decoding; this package handles source selection, limits,
invalid-sample masks and conservative coordinates.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_raster-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Read a selected raster band

```python
from scientific_io_raster import GeoTiffReader

reader = GeoTiffReader("measurement.tif", max_pixels=0, band=1)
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

`band` is one-based. `max_pixels=0` disables the total-source-pixel cap, not the
memory cost of a requested selection. The stored dtype is reported in descriptors;
mask-aware reads currently return float64/complex128 with invalid samples as NaN.
64-bit integer raster samples are rejected to avoid silent precision loss.
Complex GeoTIFF access requires an explicit supported interpretation; the generic
constructor defaults to real samples.

## Other entry points and limits

- `scientific_io_raster.tiff.TiffReader(path, max_pixels)` reads the first ordinary
  TIFF page through its matrix API; it is not a multi-page browser.
- `scientific_io_raster.envi.EnviReader(path, max_pixels, band=1)` resolves a local
  header/data pair and retains interpreted source coordinates.
- `scientific_io_raster.jpeg2000.Jpeg2000Reader(path, max_pixels, selection=1)`
  provides source bands and a supported composite selection.

Decoder availability depends on the installed GDAL/Pillow build. Compressed
windows may decode full tiles. Source crop methods exist for supported layouts;
for example, ENVI crops require affine rather than GCP/RPC georeferencing. There
is no general format-conversion or application editing API here.

Summaries use `RasterMetadata`/`TiffMetadata`. Decoder profiles may contain objects
requiring host conversion before JSON transport. See [reader boundaries](../../docs/readers.md).
