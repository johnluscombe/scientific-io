# scientific-io-core

Application-independent dataset descriptors, numerical source contracts,
quantities, coordinate helpers and summary metadata infrastructure. This package
depends on NumPy and does not detect or open product files.

## Installation

Requires Python 3.12 or later. This coordinated 0.1.0 set is unreleased; these
commands install a maintainer-provided or locally built wheel, not a promised
public-registry package. Keep its matching scientific-io dependency wheels in the
same directory:

```sh
python -m pip install --find-links /path/to/dist \
    /path/to/dist/scientific_io_core-0.1.0-py3-none-any.whl
```

Pip resolves third-party dependencies through its configured indexes. See the
[repository README](../../README.md) for building the complete set, and
[release instructions](../../docs/releasing.md) for distribution checks.

## Describe a source array

```python
from scientific_io_core import DatasetDescriptor

dataset = DatasetDescriptor(
    id="measurement",
    name="Source measurement",
    shape=(100, 200),
    dtype="complex64",
    dimensions=("row", "column"),
    unit=None,
)
print(dataset.id, dataset.shape, dataset.dimensions)
```

`DatasetReader` describes `datasets()`, `read_dataset(dataset_id, selection)` and
`close()`. It is a structural protocol, not a file-opening factory or a guarantee
that every family implements it. Selections use original dimension order and
positive-stride slices; returned arrays can differ from stored dtype for mask
handling.

## Metadata and ownership

`MetadataModel` provides read-only mapping compatibility and explicit `.to_dict()`
conversion. `SummaryMetadata` adds declared fields and protected top-level
`extra_fields`. Nested vendor objects retain their original types and mutability;
applications still own final JSON serialization.

The protocol has no universal writer or context-manager requirement. Concrete
readers own their handles and should be closed after use. See
[architecture](../../docs/architecture.md) and [family APIs](../../docs/readers.md).
