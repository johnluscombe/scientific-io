# Change notes

## 0.1.0 — Unreleased

- Independent Python distributions for shared contracts, raster source reading,
  and native Capella SLC/GEC/GEO support.
- Dataset descriptions and selected-array reads without any Nova dependency.
- Installed-package tests, synthetic fixtures, Ruff, and cross-platform CI.
- Wheel-based integration with the Nova Capella reader plugin.

- Extracted NGA SICD/SIDD/CPHD/CRSD, NASA UAVSAR, NISAR, remaining Raster,
  and raw/NumPy/MATLAB/HDF5/CSV source access into independent packages.
- Kept Nova presentation and import-descriptor handling in consumer adapters.
- Added standalone product reads and family validation tests; retained consumer
  integration and GUI verification.

- Replaced array configuration and inspection dictionaries with documented
  dataclasses, including raw, CSV and coordinate options. Validated input
  conversion and explicit JSON serialization preserve Nova workspace payloads.

- Added immutable product metadata classes for arrays, raster/TIFF, Capella,
  NGA, UAVSAR, and NISAR, with named attributes, vendor extensions, and explicit
  dictionary serialization at Nova adapter boundaries.

- Expanded installed-wheel tests across all seven packages, including real TIFF,
  ENVI and JPEG 2000 decoding, array layouts and coordinates, NGA metadata and
  native crops, all supported lossless codecs, UAVSAR layers, and NISAR science
  products. Added a 99% combined statement/branch coverage floor and documented
  HTML, XML and JSON reports.
