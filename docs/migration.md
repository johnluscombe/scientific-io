# Reader extraction status

All currently supported scientific reader families now live in this repository:
Capella, NGA, NASA Airborne SAR, NISAR, numerical Raster, and scientific arrays.
This changes code ownership, not the supported product variants or processing
algorithms.

The Nova plugins retain their SDK entry points, manifests, settings, ribbon
integration, source-selection presentation, worker startup, and GUI tests.
Pure source-validation tests and representative synthetic fixtures are also
present in scientific-io so the packages can be tested independently.

Nova retains the data-import dialog, persisted `.novaarray` interpretation,
preview PNG generation, JSON transport and scientific display/analysis workers.
The arrays package owns container inspection, source opening and numerical plane
reading. Raster adapters retain source-selector labels and workspace capabilities.

## Updating consumers

1. Build all packages with `python scripts/build.py`.
2. Test the installed wheels with `python scripts/install.py --force-reinstall`
   and `python scripts/test.py`.
3. From each affected Nova plugin, run
   `python scripts/refresh-scientific-io.py ../scientific-io/dist`.
4. Run the same command from Nova to refresh its built-in Raster/arrays wheels.
5. Run consumer Python, TypeScript, and relevant GUI tests.
6. Repack external reader archives for Nova's vendor directory and explicitly
   reinstall the archives to refresh lockfile integrity.

Core changes require refreshing every consumer. Raster changes require refreshing
both Nova and Capella. The build does not silently fetch sibling repositories.
Requirements include wheel hashes so Nova's managed environment cache changes
when an unreleased 0.1.0 wheel changes. Published releases must get new versions.

Remaining work is API evolution, especially common multidimensional browsing,
not relocation of more existing scientific reader families. SVG and video are
application-native display capabilities and have not been moved to Python.
