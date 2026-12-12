# scientific-io-arrays

Inspect raw binary, NPY/NPZ, MATLAB, HDF5 and CSV data without an application UI.
Dense array access preserves the source's numerical values and ownership rules.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_arrays-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Minimal NPY plane example

This example creates its own small input; it does not need a vendor product:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scientific_io_arrays import ArrayConfiguration, ArrayReader

with TemporaryDirectory() as directory:
    source = Path(directory) / "measurement.npy"
    np.save(source, np.arange(24, dtype="float32").reshape(4, 6))
    configuration = ArrayConfiguration(
        source=source,
        format="npy",
        shape=(4, 6),
        row_axis=0,
        column_axis=1,
        indices=(0, 0),
    )
    reader = ArrayReader(configuration)
    try:
        values = reader.read(slice(1, 3), slice(2, 5))
        print(values.shape)  # (2, 3)
    finally:
        reader.close()
```

## Declared source models

- `ArrayConfiguration`: source path, container, dimensions, plane and indices.
- `RawBinaryLayout`: stored dtype, byte order and header offset.
- `CsvOptions`: delimiter, headers, matrix/column layout and sample interpretation.
- `AxisConfiguration`: labels, units, regular spacing or coordinate dataset names.
- `SourceInspection`, `DatasetInfo`, `SourceDefaults`: typed discovery results.

Configuration dataclasses are immutable and validate choices before source files
are opened. Shapes and fixed indices are tuples, so mutating an input JSON list
does not change an existing reader. Raw dimensions live in `ArrayConfiguration`
because all source formats share the same plane geometry.

```python
from pathlib import Path
from scientific_io_arrays import (
    ArrayConfiguration,
    ArrayReader,
    RawBinaryLayout,
)

configuration = ArrayConfiguration(
    source=Path("samples.bin"),
    format="raw",
    shape=(100, 200),
    row_axis=0,
    column_axis=1,
    indices=(0, 0),
    raw=RawBinaryLayout(dtype="float32", byte_order="little", offset=64),
)
reader = ArrayReader(configuration)
try:
    values = reader.read(slice(10, 20), slice(30, 40))
finally:
    reader.close()
```

## Inspection and JSON adapters

```python
from scientific_io_arrays import inspect_source

inspection = inspect_source("measurements.h5")
for dataset in inspection.datasets:
    print(dataset.name, dataset.shape, dataset.dtype, dataset.supported)

payload = inspection.to_dict()  # JSON-compatible lists and camel-case fields.
```

`ArrayConfiguration.from_mapping()` accepts the existing JSON field names and
ignores application-owned marker fields. `ArrayReader` and `open_array` also
accept mappings at their input boundary for compatibility, then normalize them
to declared models. Typed consumers can use dataclasses directly.

`ArrayConfiguration.to_dict()` produces a source interpretation without adding
application-specific marker fields. Nova's adapter retains its original saved
descriptor and converts inspection results to JSON. Arbitrary source metadata
and attribute dictionaries remain flexible.

## Scope and memory limits

Supported inputs are dense numeric arrays. Object/string arrays and unsupported
structured layouts are rejected. NPY and supported HDF5 selections can use mapped
or selected storage access; compressed NPZ, MATLAB or CSV paths may need to load a
whole variable before a smaller plane is returned. Selecting a small display
window is not a universal out-of-core guarantee.

The caller must choose a dataset and dimensions explicitly. Raw binary additionally
needs a known dtype, byte order, offset and shape. Inspection cannot infer an
undocumented binary schema. Native inputs remain unchanged; general application
editing/conversion workflows are outside this reader API. See
[reader boundaries](../../docs/readers.md).
