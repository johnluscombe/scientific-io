# Change notes

## 0.1.0 — Unreleased

Initial coordinated release candidate for seven application-independent Python
distributions. This version has not been published; the date and distribution
terms remain release decisions.

### Source readers

- Shared dataset descriptors/protocols, quantities, coordinate helpers and typed
  metadata infrastructure in `scientific-io-core`.
- TIFF/BigTIFF, GeoTIFF, ENVI and JPEG 2000 selected-source access in Raster,
  including masks, conservative coordinates and supported native crops.
- Raw binary, NPY/NPZ, MATLAB, HDF5 and CSV inspection and selected planes in arrays.
- Native Capella complex SLC and detected GEC/GEO TIFF interpretation.
- NGA SICD/SIDD image access, CPHD selected channels/PVP context and supported
  lossless decompression, plus first-channel uncompressed CRSD receive access.
- NASA UAVSAR scattering/covariance measurements and AIRSAR POLSAR/TOPSAR products,
  including supported compressed Stokes, DEM, VV amplitude, incidence and correlation.
- NISAR RSLC, GSLC, GCOV, RIFG, RUNW, GUNW, ROFF and GOFF science-layer access.

### Contracts and integration

- Immutable array configuration/discovery models with explicit mapping conversion.
- Product-specific summary metadata records, including AIRSAR, with named fields,
  vendor extensions and read-only legacy mapping access.
- Wheel-based consumption by Nova and Spectra backends/reader adapters. Application
  manifests, transports, visualization, editing and SAR processing remain outside
  this repository.

### Validation and known scope

- Installed-wheel tests, synthetic product fixtures, Ruff and a CI matrix for
  Linux/macOS/Windows on Python 3.12 and 3.14.
- Statement/branch coverage reporting with a configured 99% combined floor.
- Family APIs remain different; a universal hierarchical browsing/writing API is
  not part of this release. Supported product families do not imply exhaustive
  specification coverage. See [reader boundaries](docs/readers.md).
- Release preparation docs cover local builds without GitHub Actions, artifact
  checks, coordinated versioning and downstream snapshot updates.
