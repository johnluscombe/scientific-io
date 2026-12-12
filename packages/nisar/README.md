# scientific-io-nisar

Selected science measurements from recognized NISAR HDF5 products. Implemented
families are RSLC/GSLC, GCOV, interferometric RIFG/RUNW/GUNW and offset ROFF/GOFF.
The package depends on core, HDF5 and Rasterio, not Nova or Spectra.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_nisar-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Read a selected science layer

```python
from scientific_io_nisar import NisarReader

reader = NisarReader("product.h5", selection=1)
try:
    print(reader.get_data_size_as_tuple())
    values = reader.read(slice(0, 4), slice(0, 8))
    print(values.shape)
    print(reader.metadata())
    print(reader.axes())
finally:
    reader.close()
```

`selection` is one-based within the reader's discovered layers. Inspect metadata
before choosing another layer; different products can expose different science
quantities, frequencies, polarizations, and offset-estimation layers.

## Interpretation and limitations

Reads retain source science quantities, including complex samples or real
covariance/interferometric/offset values as appropriate. Product-specific shape,
encoding, layer-count and coordinate validation remain in effect. Listing a
product family does not promise every possible HDF5 layout or product revision.

`NisarMetadata` supplies a typed summary. Source fill values and units influence
interpretation; missing coordinate context is not invented. Radar-grid slant-range
and zero-Doppler coordinates are distinct from geocoded map coordinates. The
reader does not perform terrain correction, phase unwrapping, image formation,
or a new geospatial reprojection as part of opening a file.

No universal dataset writer or common descriptor API across all families is
promised. Close the reader on every exit path. See [reader boundaries](../../docs/readers.md).
