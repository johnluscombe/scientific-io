# How the pieces fit together

A reader is a librarian: it knows a file's organization and how to retrieve its
measurements. The application decides whether to show those measurements in an
image, table, map or plot.

## Current consumers and dependency direction

```text
Nova built-in readers / reader plugins ─┐
                                        ├─ scientific-io reader packages ─ core
Spectra backend / reader plugins ────────┘
```

Spectra adapters already exist for NGA imagery, Capella, and NASA airborne SAR.
Its generic numerical backend consumes arrays directly. These are current
consumers, not proposed future integrations. Nova also uses NISAR and numerical
Raster readers. Applications may expose different subsets of the shared APIs.

| Distribution  | Dependencies within this repository |
| ------------- | ----------------------------------- |
| core          | None                                |
| raster        | core                                |
| arrays        | core                                |
| capella       | core, raster                        |
| nga           | core                                |
| nasa-airborne | core                                |
| nisar         | core                                |

Decoder dependencies are separate: for example, NISAR uses Rasterio but does not
depend on the scientific-io Raster distribution. Each package's `pyproject.toml`
is the authoritative dependency list. All internal distribution dependencies are
currently pinned to coordinated version 0.1.0.

## What the shared packages own

- Core: dataset descriptors/protocols, source quantities, coordinate helpers and
  metadata record infrastructure. The dataset protocol allows more than two axes.
- Raster: selected-band access, missing samples, conservative physical coordinates
  and supported source crop writers.
- Arrays: container discovery and configured numerical planes, including raw
  layouts, fixed higher-dimensional indices and MATLAB interpretation.
- Capella: native product recognition and SLC/GEC/GEO source interpretation.
- NGA: SICD/SIDD samples and metadata, CPHD channels/PVP context and supported
  signal decompression, CRSD receive data and supported source operations.
- NASA airborne: UAVSAR annotations/measurements and AIRSAR POLSAR/TOPSAR layouts.
- NISAR: recognized complex, covariance, interferometric and offset measurements.

Each package owns its source tests. Synthetic fixtures and fixture generators live
in the relevant package tests; their coverage does not establish support for every
real acquisition or specification variant.

## What application adapters own

Nova owns `SourceAdapter`, plugin manifests/settings, ribbons, display scaling,
progress/cancellation transport, preview generation and workspace descriptors.
Fields such as `supportsCrop`, `productType` and `nova_family` belong to its adapter.
Its generic scientific worker performs application analysis and visualization.

Spectra owns hierarchical browsing and view selection, bounded table/preview
presentation, edit overlays, export workflows and its reader/writer SDK contracts.
Its adapters translate family-specific APIs into Spectra datasets. Those richer
browsing contracts must not be confused with the smaller scientific-io
`DatasetReader` protocol.

Neither application nor either plugin SDK is imported by scientific-io. SAR image
formation remains in the processing plugin. Generic application conversions and
editor operations are not shared reader capabilities.

## Ownership, memory and values

Readers own source handles and mappings. Use `close()` in `finally`, or a context
manager only when the specific reader supports one. Creating a NumPy view does
not transfer ownership of the underlying file; copy values if they must outlive
its reader.

Selections use original source indices and positive strides. A compressed codec
may decode an entire tile for a small window. Some container formats or signal
codecs require full-variable loading or decoded temporary storage. A bounded
selection does not guarantee that every decoder's internal I/O is windowed.

Source readers do not apply display color maps or invent absent calibration.
Source interpretation can include documented scaling, such as CPHD amplitude
factors or AIRSAR product normalization. It must not be confused with a common
radiometric calibration applied uniformly across all families.

## Metadata and API boundaries

Summary records are immutable at the record/top-level mapping boundary. Their
vendor extension values may still contain mutable decoder objects. Use named
attributes inside Python and `.to_dict()` at adapter boundaries; a dictionary is
not automatically safe for `json.dumps` when it retains NumPy, Path, XML, or
Rasterio values. The host owns the final transport conversion.

SICD/SIDD wrappers return native decoder readers. Their typed summaries come from
helper functions, rather than a universal `metadata()` method. GeoTIFF/Capella
provide descriptor-based reads; a common interface across every family remains
future API work. See [reader APIs](readers.md).
