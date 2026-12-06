# scientific-io

Python readers for scientific data, independent of Nova Imagery, Spectra, or any
GUI framework. Describe what is in a product, then read selected numerical data
without loading the entire source into memory.

## Packages

| Distribution                  | Source I/O responsibility                                                                   |
| ----------------------------- | ------------------------------------------------------------------------------------------- |
| `scientific-io-core`          | Dataset contracts, source quantities, bounds, and coordinate helpers                        |
| `scientific-io-raster`        | TIFF/BigTIFF, GeoTIFF, ENVI and JPEG 2000; masks, coordinates and native crop I/O           |
| `scientific-io-arrays`        | Raw binary, NPY/NPZ, MATLAB, generic HDF5 and CSV; inspection and selected planes           |
| `scientific-io-capella`       | Native Capella SLC and GEC/GEO products                                                     |
| `scientific-io-nga`           | SICD, SIDD, CPHD and CRSD; source coordinates, calibration interpretation and SIDD crop I/O |
| `scientific-io-nasa-airborne` | UAVSAR annotation parsing and complex/covariance measurements                               |
| `scientific-io-nisar`         | NISAR complex, covariance, interferometric and offset product measurements                  |

All scientific reader families currently implemented in Nova have been extracted.
The packages wrap established decoders such as Rasterio, SarPy and SARkit rather
than implementing replacement TIFF/NITF codecs. Native browser image and video
playback, display editing, scientific processing algorithms, and Nova-specific
workspace descriptors remain in their application or plugin.

Each package has its own `pyproject.toml`, source, tests, and dependencies.
Releases initially share version **0.1.0**. No distributions have been published.
Package names have not been reserved on a public registry. Licensing must be established before publication.

## Build and test

Use Python 3.12 or later in a virtual environment:

```sh
python -m pip install -r requirements-dev.txt
python scripts/build.py
python scripts/install.py
python scripts/test.py
ruff check .
ruff format --check .
```

The build produces independent wheels and source archives in `dist/`. Tests
import installed packages, rather than silently importing their source folders.
Measure statement and branch coverage against the installed wheels:

```sh
python scripts/test.py --coverage
python -m coverage report
python -m coverage html
python -m coverage xml
python -m coverage json
```

Open `coverage/html/index.html` for the line-by-line report. CI publishes the
HTML, XML and JSON reports as artifacts and enforces a 99% combined coverage
floor. The tests exercise real synthetic containers, source values, physical
coordinates, masks, native crops, calibration, compression and malformed inputs.
No reader modules or error paths are excluded to inflate the percentage.

For active development, editable installs are also supported:

```sh
python -m pip install -e packages/core -e packages/raster -e packages/capella
```

## Read a product

```python
from scientific_io_capella import open_tiff

with open_tiff("measurement.tif", max_pixels=0) as reader:
    for dataset in reader.datasets():
        print(dataset.id, dataset.shape, dataset.dtype, dataset.dimensions)

    samples = reader.read_dataset(
        "measurement", (slice(100, 200), slice(300, 400, 2))
    )
    print(reader.axes())
    print(reader.metadata())
```

`open_tiff` returns `None` for an unrecognized ordinary raster. Use `probe_tiff`
when recognition is uncertain. `max_pixels=0` disables the total-source-pixel
limit; the returned array still occupies memory proportional to the selection.
Reads preserve stored orientation and values, with invalid samples represented
by NaN. Current raster reads return float64 or complex128 for mask handling;
the descriptor reports the stored dtype. Integer 64-bit rasters are rejected to
avoid silent precision loss. Vendor calibration factors are not applied.

## Consuming from Nova

Each Nova reader plugin bundles the wheels it needs and installs them through its
normal managed Python environment. No sibling checkout is required at runtime,
in CI, or during an ordinary plugin build.

After changing the shared library:

```sh
python scripts/build.py
# From the nova-capella-reader checkout:
python scripts/refresh-scientific-io.py ../scientific-io/dist
npm test
```

Commit the updated wheels and requirements together in the consuming repository.
Each consumer has the same refresh command; Nova's script updates its built-in Raster wheels. The refresh scripts include wheel hashes in requirements comments so Nova creates
a fresh managed environment when unreleased 0.1.0 wheels change.

See [architecture](docs/architecture.md) for the ownership boundary and
[the migration plan](docs/migration.md) for the remaining readers.

## Reader APIs

The extraction preserves existing decoder behavior and family APIs. Raster and
Capella expose the dataset descriptor/selection protocol. NGA readers retain
their SarPy-compatible methods; NASA and NISAR expose selected measurement reads.
A unified multidimensional browsing interface across all families is future work,
not a promise of this extraction. See [reader APIs](docs/readers.md).
