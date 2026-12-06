# scientific-io-arrays

Inspect raw binary, NPY/NPZ, MATLAB, HDF5 and CSV data without an application UI.
Dense array access preserves the source's numerical values and ownership rules.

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
