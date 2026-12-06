# Reader APIs and source locations

Each family speaks its source format. The APIs below preserve the established
reader behavior while removing dependencies on Nova's worker and UI.

| Package/module                  | Main entry                                            | Reads                                                                     |
| ------------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------- |
| `scientific_io_capella`         | `open_tiff(path, max_pixels)`                         | Complex SLC or detected GEC/GEO measurement                               |
| `scientific_io_nga.sicd`        | `open_reader(path)`                                   | SarPy SICD source samples and native metadata                             |
| `scientific_io_nga.sidd`        | `open_reader(read_details(path))`                     | SarPy derived image samples and native metadata                           |
| `scientific_io_nga.cphd`        | `open_reader(path, channel=1)`                        | Selected CPHD signal channel, supported decompression and PVP coordinates |
| `scientific_io_nga.crsd`        | `CrsdReader(path)`                                    | First supported receive signal matrix and per-vector amplitude scaling    |
| `scientific_io_nasa_airborne`   | `UavsarReader(path, selection=1)`                     | Selected UAVSAR scattering/covariance measurement                         |
| `scientific_io_nisar`           | `NisarReader(path, selection=1)`                      | Selected NISAR science layer and coordinates                              |
| `scientific_io_raster`          | `GeoTiffReader(path, max_pixels, band=1)`             | Selected real or explicitly allowed complex raster band                   |
| `scientific_io_raster.tiff`     | `TiffReader(path, max_pixels)`                        | First ordinary TIFF page                                                  |
| `scientific_io_raster.envi`     | `EnviReader(path, max_pixels, band=1)`                | Local ENVI header/data pair                                               |
| `scientific_io_raster.jpeg2000` | `Jpeg2000Reader(path, max_pixels, selection=1)`       | JP2/codestream source bands and supported composite                       |
| `scientific_io_arrays`          | `inspect_source(path)` / `ArrayReader(configuration)` | Dense numeric raw, NumPy, MAT, HDF5 and CSV arrays                        |

For selected matrix readers, use `get_data_size_as_tuple()`,
`read(row_slice, column_slice)`, and `close()`. Readers backed by SarPy retain
that library's associated metadata methods. Always close the reader in a
`finally` block unless it supports a context manager.

The `ArrayConfiguration` dataclass contains source path, format, dataset name,
shape, row/column dimensions and fixed indices for other dimensions. Raw sources
also specify dtype, byte order and offset. It contains no Nova marker requirement;
Nova validates its own persisted descriptor before constructing the shared reader.

The generic `DatasetReader` protocol is implemented by Raster/Capella. Adoption
by every family, enumeration of all PVP/support arrays, and a complete general
hierarchical browsing model are separate future API work.

Raw metadata helpers live in each family's `metadata.py`; they return source
structures or original XML text documents, not Nova dialog objects. The host
handles serialization of NumPy, XML, and Rasterio objects.

No shared source module imports Nova, its SDK, `source_adapter`, or ribbon code.
Heavy decoder dependencies are installed per distribution. All packages currently
use coordinated version 0.1.0 and are unpublished.

Array inspection returns `SourceInspection`, containing `DatasetInfo` and
`SourceDefaults` models. Use attributes in Python and `.to_dict()` at JSON
boundaries. Raw and CSV options are `RawBinaryLayout` and `CsvOptions`; coordinate
choices use `AxisConfiguration`. The arrays package README shows typed examples.

## Typed summary metadata

Reader `metadata()` methods return immutable, product-specific records: `ArrayMetadata`,
`RasterMetadata`, `TiffMetadata`, `CapellaSlcMetadata`, `CapellaDetectedMetadata`,
`SicdMetadata`, `SiddMetadata`, `CphdMetadata`, `CrsdMetadata`, `UavsarMetadata`, and
`NisarMetadata`. Import these classes from their reader package.

Use named attributes for source code and `metadata.to_dict()` at a JSON boundary.
For example, array metadata exposes `source_file` as a `Path`, `source_shape` as a
shape tuple, and `slice_indices` as an index tuple. Its display dictionary retains
human-readable labels and formatted dimensions. Existing read-only dictionary
access, such as `metadata["Source shape"]`, also works.

Product summaries retain undeclared vendor fields in `extra_fields`. This protects
against dropping source attributes as formats evolve. The record and top-level
extension mapping are immutable; nested vendor values retain their original types.
Raw XML, HDF5 attributes, and other complete vendor metadata remain in their source
structure rather than being forced into the summary schema. Nova adapters convert
summary records to plain dictionaries before display and JSON serialization.
