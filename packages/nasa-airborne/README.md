# scientific-io-nasa-airborne

Shared source readers for NASA UAVSAR annotations/measurements and AIRSAR
POLSAR/TOPSAR products. Samples retain their documented source interpretation;
the package does not perform general image formation or display processing.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_nasa_airborne-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Read a UAVSAR measurement

```python
from scientific_io_nasa_airborne import UavsarReader

reader = UavsarReader("product.ann", selection=1, max_pixels=0)
try:
    print(reader.get_data_size_as_tuple())
    values = reader.read(slice(0, 4), slice(0, 8))
    print(values.shape)
    print(reader.metadata())
    print(reader.axes())
finally:
    reader.close()
```

The annotation and referenced measurements must be kept together. Selection is
one-based. Supported measurements include complex scattering and interpreted
covariance products; their values are not all interchangeable physical quantities.
Only supported little-endian layouts are accepted. References cannot escape the
product directory; unsupported header/trailer and sample encodings are rejected.

## Read an AIRSAR layer

```python
from scientific_io_nasa_airborne import AirsarReader

reader = AirsarReader("product.demi2", selection=1, max_pixels=0)
try:
    values = reader.read(slice(0, 4), slice(0, 8))
    print(values.shape)
    print(reader.metadata())
finally:
    reader.close()
```

Implemented AIRSAR layouts include integrated POLSAR/TOPSAR compressed Stokes and
TOPSAR DEM, VV amplitude, incidence and correlation products. Polarimetry is
normalized; general calibration gain is not applied. Historical VAX, compressed
scattering-matrix and AZIMUTH line-order encodings are unsupported.

`UavsarMetadata` and `AirsarMetadata` describe typed summaries. Physical axes are
provided only when supported by source information. Reads are selected/windowed;
zero disables the total-source-pixel cap but does not bound a full requested
array. Native UAVSAR cropping is unsupported. See [reader boundaries](../../docs/readers.md).
