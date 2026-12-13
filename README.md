# scientific-io

[![Python: 3.12, 3.13, 3.14](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](docs/releasing.md#2-prepare-a-clean-environment)

Python source readers for scientific data, independent of Nova Imagery, Spectra
Explorer, their SDKs, and GUI frameworks. Inspect what a product contains and read
selected numerical samples in their original source coordinates.

Supported Python versions are **3.12, 3.13 and 3.14**. The configured CI matrix
covers all three versions; Python 3.15 is currently excluded.

## Packages

| Distribution                  | Import                        | Responsibility                                                                                           |
| ----------------------------- | ----------------------------- | -------------------------------------------------------------------------------------------------------- |
| `scientific-io-core`          | `scientific_io_core`          | Dataset contracts, metadata records, quantities and coordinate helpers                                   |
| `scientific-io-raster`        | `scientific_io_raster`        | TIFF/BigTIFF, GeoTIFF, ENVI and JPEG 2000; selected bands, masks, coordinates and supported native crops |
| `scientific-io-arrays`        | `scientific_io_arrays`        | Raw binary, NPY/NPZ, MATLAB, HDF5 and CSV; discovery and configured numerical planes                     |
| `scientific-io-capella`       | `scientific_io_capella`       | Native Capella complex SLC and detected GEC/GEO products                                                 |
| `scientific-io-nga`           | `scientific_io_nga`           | SICD, SIDD, CPHD and CRSD source access, metadata and supported source operations                        |
| `scientific-io-nasa-airborne` | `scientific_io_nasa_airborne` | UAVSAR scattering/covariance measurements and AIRSAR POLSAR/TOPSAR products                              |
| `scientific-io-nisar`         | `scientific_io_nisar`         | RSLC, GSLC, GCOV, RIFG, RUNW, GUNW, ROFF and GOFF science layers                                         |

Each package has its own README, dependencies, tests and `pyproject.toml` under
[`packages/`](packages/). Reader packages use established decoders including
Rasterio/GDAL, Pillow, SarPy and SARkit. Listed families describe implemented
readers, not complete coverage of every revision or encoding in a specification.
See [reader APIs and limitations](docs/readers.md).

## Installation

All seven distributions use the coordinated version **0.1.0**. The package
metadata declares
`LicenseRef-Proprietary`; distribution terms must be finalized before publication.
No license grant is implied by these development instructions.

Use Python 3.12, 3.13 or 3.14 in a virtual environment. Download the matching
wheel set or build it locally. Install only the reader family you need, with the
other scientific-io wheels available for its pinned dependencies:

```sh
python -m pip install --find-links /path/to/scientific-io/dist \
    /path/to/scientific-io/dist/scientific_io_capella-0.1.0-py3-none-any.whl
```

Third-party dependencies are resolved through pip's configured indexes. A fully
offline installation also needs wheels for those dependencies. Installing a wheel
set does not require Nova, Spectra, or sibling source checkouts.

## Read a product

```python
from scientific_io_capella import open_tiff

reader = open_tiff("measurement.tif", max_pixels=0)
if reader is None:
    raise ValueError("Not a recognized native Capella TIFF")

try:
    for dataset in reader.datasets():
        print(dataset.id, dataset.shape, dataset.dtype, dataset.dimensions)

    samples = reader.read_dataset(
        "measurement", (slice(100, 200), slice(300, 400, 2))
    )
    print(samples.shape)
    print(reader.axes())
    print(reader.metadata())
finally:
    reader.close()
```

`open_tiff` returns `None` for an unrecognized ordinary raster. Use `probe_tiff`
when recognition is uncertain. `max_pixels=0` disables the total-source-pixel
limit; it does not limit the memory allocated for the requested selection.
Current raster/Capella mask-aware reads return float64 or complex128, while
descriptors describe stored sample dtypes. They reject 64-bit integer rasters to
avoid silent precision loss. Vendor radiometric factors are not applied to these
Capella reads.

## Develop, build and test

From the repository root, with a virtual environment active:

```sh
python -m pip install -r requirements-dev.txt
python scripts/build.py
python scripts/install.py --force-reinstall
python scripts/test.py
ruff check .
ruff format --check .
```

The build produces seven wheels and seven source archives in `dist/`. Tests import
installed distributions. Reinstall rebuilt wheels before testing; otherwise an
unchanged development version can leave an older package installed.

```sh
python scripts/test.py --coverage
python -m coverage report
python -m coverage html
python -m coverage xml
python -m coverage json
```

Open `coverage/html/index.html` for the detailed report. Coverage includes all seven
installed packages and enforces a 99% combined statement/branch floor. Coverage is
an implementation test metric, not a percentage of format-specification support.
CI is configured for Linux, macOS and Windows on Python 3.12, 3.13 and 3.14;
a local run only verifies its own platform/interpreter. The matrix is not a claim that every
supported Python version has been tested.

Editable installs are useful during development, but release validation should
use installed wheels in a clean environment:

```sh
python -m pip install -e packages/core -e packages/raster -e packages/capella
```

## Application integration

Nova's built-in readers and external reader plugins consume these wheels.
Spectra's numerical backend and NGA, Capella and NASA airborne reader adapters
also consume them. Applications own discovery UI, transport, visualization,
editing workflows and plugin packaging. Family APIs differ; a universal browsing
or writing interface is not yet provided by scientific-io.

- [Architecture and package ownership](docs/architecture.md)
- [Reader APIs, examples and limitations](docs/readers.md)
- [Consumer updates and extraction status](docs/migration.md)
- [Local release procedure](docs/releasing.md)
- [Change notes](CHANGENOTES.md)
