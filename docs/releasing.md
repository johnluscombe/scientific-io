# Releasing scientific-io locally

This procedure prepares a coordinated release without GitHub Actions. It does not
publish anything merely by running the existing build/test scripts. Commands use
the current 0.1.0 package set; review version-dependent steps before reusing them.

## 1. Resolve the release decisions

Before distributing a release, record:

- Version and tag convention for all seven distributions. Package metadata and
  exact internal dependency pins must agree. An alpha Python version such as
  `0.1.0a1` must be written into the packages; marking a GitHub Release as a
  prerelease does not change a wheel's version.
- Distribution destination: GitHub assets, a private wheel index, or a public
  registry. Public package-name availability has not been established.
- Distribution/license terms. Current metadata is `LicenseRef-Proprietary`; the
  repository does not yet contain finalized license terms. Do not substitute an
  open-source license or claim redistribution rights without that decision.
- Scope and known limitations, with links to [reader boundaries](readers.md).
  Synthetic fixtures and high code coverage are not specification certification.
- The commit whose source will produce the artifacts. Release from a clean,
  reviewed checkout, not an application checkout's mutable wheel bundle.

Keep `CHANGENOTES.md` unreleased until scope/version are finalized. At release
cutting, replace the heading with the chosen version and actual release date.
Add a new Unreleased section for subsequent work when appropriate.

## 2. Prepare a clean environment

The project requires Python 3.12 or later. CI currently defines Python 3.12 and
3.14 on Linux, macOS and Windows. Record which combinations actually passed;
running this procedure on one Mac is not a replacement for all matrix results.

From the repository root on macOS/Linux:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install twine
```

On Windows use `py -3.12 -m venv .venv` and the appropriate activation command,
for example `.venv\Scripts\Activate.ps1` in PowerShell. Use a genuinely fresh
virtual environment for final validation; creating one over an existing directory
does not remove previously installed packages.

Twine is an additional artifact-validation tool, not a reader runtime dependency.
Dependency installation needs an index or a pre-provisioned wheelhouse. Review the
resolved third-party versions and record them with the test results.

## 3. Build and validate installed packages

Move previous `dist/` output outside the checkout before the final build. Do not
mix old versions or validation outputs into the release asset directory.

```sh
ruff check .
ruff format --check .
python scripts/build.py
python -m twine check dist/*.whl dist/*.tar.gz
python scripts/install.py --force-reinstall
python -m pip check
python scripts/test.py --coverage
python -m coverage report
python -m coverage html
python -m coverage xml
python -m coverage json
```

For version 0.1.0, expect seven wheels and seven source archives. The wheels are
Python-only distributions, but their NumPy/GDAL/HDF5/SarPy/SARkit dependencies and
file-handling behavior still need platform testing. Inspect archives for source,
package README, `py.typed`, dependency/version metadata, and the agreed license
files once those have been supplied.

The coverage report enforces the configured 99% combined statement/branch floor.
Keep the detailed reports as validation evidence; do not silently remove modules
or failures to meet the threshold. Tests run against installed distributions, so
reinstall rebuilt wheels rather than relying on unchanged development versions.

Also verify the source archives can build in a provisioned environment, writing
those check wheels to a separate scratch directory:

```sh
python -m pip wheel --no-deps --no-build-isolation \
    --wheel-dir /path/to/sdist-check dist/*.tar.gz
```

`--no-build-isolation` assumes build requirements from `requirements-dev.txt` are
installed. Do not replace the release wheels with this scratch output casually.
Test the selected final artifacts, and record interpreter, OS, dependencies and
any unavailable checks. Repeat platform tests on actual additional machines or
suitable self-hosted runners when hosted Actions compute is unavailable.

## 4. Freeze artifacts and checksums

Once validated, retain the exact artifact bytes. From a POSIX shell:

```sh
python - <<'PY'
from hashlib import sha256
from pathlib import Path

artifacts = sorted([*Path("dist").glob("*.whl"), *Path("dist").glob("*.tar.gz")])
assert len(artifacts) == 14, "Expected the clean seven-package release set"
lines = [f"{sha256(file.read_bytes()).hexdigest()}  {file.name}\n" for file in artifacts]
Path("dist/SHA256SUMS").write_text("".join(lines), encoding="utf-8")
PY
```

The Python body can also be run from a script on Windows. The count assumes the
current seven-package layout. Keep the checksums with the artifacts and release
record. Do not rebuild after producing the final checksums without revalidating
and regenerating them.

The current scripts have coordinated-version assumptions: `scripts/install.py`
constructs **0.1.0** wheel filenames, and each package pins its scientific-io
dependencies to **0.1.0**. For a different release version, update these locations,
all seven project versions, docs/examples and downstream requirements together
before building. The build script itself reads versions from package metadata.

## 5. Create a draft GitHub Release

Review repository ownership/remotes, then tag the exact validated commit. These
commands create remote state and belong to the maintainer's release decision:

```sh
git tag -a v0.1.0 -m "scientific-io 0.1.0"
git push origin v0.1.0
gh release create v0.1.0 dist/*.whl dist/*.tar.gz dist/SHA256SUMS \
    --verify-tag --draft --title "scientific-io 0.1.0" \
    --notes-file CHANGENOTES.md
```

Use the chosen version/tag instead of copying 0.1.0 blindly. Add `--prerelease`
when that is the intended GitHub release status. You can alternatively create a
draft and upload the same assets in GitHub's Releases UI. Creating/uploading a
release does not require an Actions build; inspect workflow triggers before
pushing commits or tags if you want to avoid starting other workflows.

Review notes, assets, checksums and installation from the downloaded wheel set.
Publish the draft only after that review. Keep the validated source commit and
asset hashes in the release record. Do not publish to a package registry as an
implicit side effect of the GitHub release.

## 6. Registry publication, if chosen

Registry publication is a separate step after naming, ownership, licensing and
credentials are settled. Respect the dependency order:

1. core;
2. raster, arrays, NGA, NASA airborne and NISAR after core is available;
3. Capella after both core and raster are available.

Test installation into a new environment from the intended distribution channel.
Every exact scientific-io dependency pin must resolve there. Readers also require
their declared third-party dependencies. Never replace the contents of a published
version; corrections require a new version.

## 7. Move down the consumer chain

Use the immutable released wheel set and [consumer update guide](migration.md):

1. Update the affected Nova/Spectra backends and reader plugin wheel bundles.
2. Reinstall dependencies and run each consumer's Python and TypeScript tests.
3. Rebuild standalone plugin archives and run desktop integration tests.
4. Refresh application vendor tarballs explicitly and verify lockfile integrity.
5. Validate and release the consuming plugins/applications from their own commits.

Only readers actually consumed by a product need to be bundled. The shared
library release does not authorize publication of any downstream repository.
