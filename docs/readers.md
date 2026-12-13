# Reader APIs and support boundaries

Family APIs preserve source semantics. They are not interchangeable implementations
of one universal file browser. All distributions use the coordinated version 0.1.0.

## Entry points

| Package/module                  | Entry point                                          | Selection and source values                                                          |
| ------------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `scientific_io_core`            | `DatasetDescriptor`, `DatasetReader`                 | Shared contracts; no format detection or file opening                                |
| `scientific_io_raster`          | `GeoTiffReader(path, max_pixels, band=1)`            | One-based raster band; mask-aware values                                             |
| `scientific_io_raster.tiff`     | `TiffReader(path, max_pixels)`                       | First ordinary TIFF page                                                             |
| `scientific_io_raster.envi`     | `EnviReader(path, max_pixels, band=1)`               | Local ENVI header/data pair                                                          |
| `scientific_io_raster.jpeg2000` | `Jpeg2000Reader(path, max_pixels, selection=1)`      | Source bands or supported composite selection                                        |
| `scientific_io_arrays`          | `inspect_source(path)`, `ArrayReader(configuration)` | Dense numerical container variables and selected planes                              |
| `scientific_io_capella`         | `probe_tiff(path)`, `open_tiff(path, max_pixels)`    | Native complex SLC or detected GEC/GEO measurement                                   |
| `scientific_io_nga.sicd`        | `open_reader(path)`                                  | Native SarPy complex-image reader                                                    |
| `scientific_io_nga.sidd`        | `open_reader(read_details(path))`                    | Native SarPy detected-image reader                                                   |
| `scientific_io_nga.cphd`        | `open_reader(path, channel=1)`                       | One-based selected signal channel, decompression and PVP context                     |
| `scientific_io_nga.crsd`        | `CrsdReader(path)`                                   | First supported uncompressed receive channel, including per-vector amplitude scaling |
| `scientific_io_nasa_airborne`   | `UavsarReader(path, selection=1)`                    | Selected scattering/covariance measurement                                           |
| `scientific_io_nasa_airborne`   | `AirsarReader(path, selection=1)`                    | Selected POLSAR/TOPSAR measurement                                                   |
| `scientific_io_nisar`           | `NisarReader(path, selection=1)`                     | One-based selected science layer                                                     |

Package READMEs provide installation and executable API examples:
[core](../packages/core/README.md), [raster](../packages/raster/README.md),
[arrays](../packages/arrays/README.md), [Capella](../packages/capella/README.md),
[NGA](../packages/nga/README.md), [NASA airborne](../packages/nasa-airborne/README.md),
and [NISAR](../packages/nisar/README.md).

## Reading and lifetime

Selected matrix readers generally expose `get_data_size_as_tuple()`,
`read(row_slice, column_slice)` and `close()`. Native SarPy readers retain their
own image/channel indexing conventions; inspect their metadata/dimensions before
selecting an image. Do not assume a common constructor, context manager, or band
argument across families.

GeoTIFF and its dataset-capable subclasses, plus Capella readers, expose
`datasets()` and `read_dataset("measurement", (row_slice, column_slice))`.
Their descriptors describe stored dtypes; mask-aware returned values currently
use float64/complex128. Ordinary `TiffReader` has its own matrix API.

Arrays use `ArrayConfiguration`: source/container, dataset name, logical shape,
row/column axes and fixed indices for other axes. Raw inputs additionally need
explicit dtype, byte order and byte offset. `SourceInspection`, `DatasetInfo` and
`SourceDefaults` describe discovery; `RawBinaryLayout`, `CsvOptions` and
`AxisConfiguration` describe interpretation. A container path alone cannot
identify an arbitrary raw layout or choose a plane in a multidimensional variable.

## Implemented scope and limitations

| Family    | Current boundary                                                                                                                                                                                                                                                              |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Raster    | GDAL/Pillow-supported encodings and explicit reader validation; ordinary TIFF uses the first page. 64-bit integer raster samples are rejected to avoid precision loss in mask-aware float reads. Crops depend on source georeferencing and writer support.                    |
| Arrays    | Dense numeric data. Object/string arrays and unsupported structured layouts are rejected; compressed or text containers may require loading a whole variable. MATLAB layout handling is format-specific.                                                                      |
| Capella   | Recognized native TIFF SLC/GEC/GEO products, not every vendor delivery variant. Preserves source interpretation without applying vendor radiometric factors.                                                                                                                  |
| SICD/SIDD | Source reading through SarPy with format-specific metadata helpers. Availability of a decoder does not establish exhaustive specification support. SIDD native cropping currently requires a plane-projected product.                                                         |
| CPHD      | Selected-channel reads and supported PVP-derived axes. GZIP, ZLIB, raw DEFLATE, BZIP2, XZ/LZMA lossless streams are recognized; product-defined/vendor codecs need a matching decoder. Phase histories are not formed images.                                                 |
| CRSD      | First supported uncompressed receive channel; not arbitrary multi-channel/compressed CRSD coverage.                                                                                                                                                                           |
| UAVSAR    | Recognized annotation-linked measurements and little-endian layouts. Referenced paths must stay inside the product directory; unsupported headers/trailers and encodings are rejected.                                                                                        |
| AIRSAR    | Integrated POLSAR/TOPSAR compressed Stokes and TOPSAR DEM, VV amplitude, incidence and correlation products. Historical VAX, compressed scattering-matrix and AZIMUTH line-order layouts are unsupported. Polarimetry is normalized; general calibration gain is not applied. |
| NISAR     | Recognized RSLC/GSLC/GCOV, RIFG/RUNW/GUNW and ROFF/GOFF layers. Layer shape, encoding and coordinate validation still constrain which variants can be opened.                                                                                                                 |

The tests use real synthetic containers and numerical assertions. They do not
constitute certification of every format revision, vendor encoding, channel
combination or production product. Coverage percentages measure exercised code,
not specification completeness.

## Summary and raw metadata

Typed summary classes include `ArrayMetadata`, `RasterMetadata`, `TiffMetadata`,
`CapellaSlcMetadata`, `CapellaDetectedMetadata`, `SicdMetadata`, `SiddMetadata`,
`CphdMetadata`, `CrsdMetadata`, `UavsarMetadata`, `AirsarMetadata` and `NisarMetadata`.
They are exported from the respective family packages.

Most adapted readers return a summary from `metadata()`. Native SICD/SIDD readers
instead use `sicd.image_metadata(reader.get_sicds_as_tuple()[index])` and
`sidd.sidd_metadata(reader.get_sidds_as_tuple()[index])`. Native metadata objects
remain available through their decoder APIs.

Summary records support named attributes, `.to_dict()` and legacy read-only
mapping access. `extra_fields` retains undeclared vendor fields; its top-level
mapping is protected, while nested values retain their original types. Host
adapters must normalize any remaining non-JSON objects before transport.

Raw metadata entry points are family-specific: some live in `metadata.py`, some
are exported helpers or native decoder accessors. Raw XML/HDF5 attributes and
complete vendor documents are distinct from the typed display summary. No reader
returns a Nova dialog or Spectra UI object.
