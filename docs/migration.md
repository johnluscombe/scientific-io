# Extraction status and updating consumers

All currently extracted scientific reader families live here: core contracts,
Raster, arrays, Capella, NGA, NASA airborne SAR and NISAR. This extraction changes
ownership; it does not claim new product variants or processing algorithms.

## Current application boundaries

Nova's built-in backend and reader plugins retain manifests, settings, worker
startup, source selection, ribbons, display/analysis, workspace descriptors and
GUI tests. The arrays package owns source inspection and configured plane reads;
Nova owns its import dialog and persisted `.novaarray` interpretation.

Spectra's generic numerical backend uses arrays. Its NGA, Capella and NASA airborne
plugins adapt family readers into its SDK's dataset hierarchy. Spectra owns views,
sparse edit overlays, save/export workflows and transport. A Spectra writer hook
is not automatically a scientific-io native writer capability.

SVG/video and native browser image capabilities remain application-owned. SAR
image formation stays in the processing plugin. Common browsing/API evolution is
future work, not unfinished relocation of those existing readers.

## Refresh development snapshots

1. Build with `python scripts/build.py` in scientific-io.
2. Install the resulting wheels with `python scripts/install.py --force-reinstall`
   and run `python scripts/test.py` against that installed set.
3. Refresh affected Nova consumers using their existing helper, for example:

    ```sh
    # From a Nova reader plugin checkout; use the actual absolute dist path.
    python scripts/refresh-scientific-io.py /path/to/scientific-io/dist
    ```

    Nova's equivalent helper updates its built-in Raster/arrays wheels.

4. For Spectra consumers, copy the affected matching wheels into the existing
   wheel bundle: `src-electron/electron-assets/backend/wheels/` in base Spectra,
   or `wheels/` in a standalone reader plugin. Use a consumer refresh helper when
   it provides this operation. Update local wheel references and any existing
   hash comments consistently; do not substitute a Nova-specific helper blindly.
5. Reinstall those local wheels into the consumer's test environment. Reusing
   version 0.1.0 does not guarantee pip will replace an existing installation.
   For an already provisioned environment, a targeted refresh can use:

    ```sh
    python -m pip install --force-reinstall --no-deps /path/to/updated-wheel.whl
    ```

    Install declared dependencies separately if they changed; `--no-deps` is only
    appropriate when those dependencies are already satisfied.

6. Run consumer Python, TypeScript and relevant desktop tests.
7. Rebuild plugin ZIPs/npm archives. If an application vendors a changed tarball
   at the same path/version, explicitly reinstall that dependency and commit the
   refreshed lockfile integrity. For a Spectra reader snapshot, for example:

    ```sh
    npm install --save-dev --ignore-scripts \
        @spectra/nga-imagery-reader@file:vendor/spectra-nga-imagery-reader-0.1.0.tgz
    ```

Use the actual dependency name and file in each consumer. Do not update unrelated
plugin bundles merely because they are neighboring checkouts.

## Which consumers need refreshing?

| Changed package | Shared wheels to consider                                  | Application consumers to verify                                       |
| --------------- | ---------------------------------------------------------- | --------------------------------------------------------------------- |
| core            | Every dependent reader's pinned core wheel                 | All affected Nova/Spectra backends and reader plugins                 |
| raster          | raster and its pinned core; Capella also depends on raster | Nova Raster and both applications' Capella adapters                   |
| arrays          | arrays and its pinned core                                 | Nova's importer and Spectra's numerical backend                       |
| capella         | capella, raster, core                                      | Nova/Spectra Capella readers                                          |
| nga             | nga, core                                                  | Nova/Spectra NGA readers and processing consumers that use these APIs |
| nasa-airborne   | nasa-airborne, core                                        | Nova/Spectra NASA airborne readers                                    |
| nisar           | nisar, core                                                | Nova NISAR reader and any other explicit consumers                    |

A release changes this process from mutable snapshots to immutable artifacts.
Published versions must never be replaced with different wheel bytes. Coordinate
package versions, exact internal dependency pins and consumer requirements when
moving beyond the current development set. See [the release procedure](releasing.md).
