"""Run package tests against installed distributions, never source-path injections."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
coverage = "--coverage" in sys.argv
if coverage:
    (ROOT / ".coverage").unlink(missing_ok=True)

for name in (
    "core",
    "raster",
    "arrays",
    "capella",
    "nga",
    "nasa-airborne",
    "nisar",
):
    subprocess.run(
        [
            sys.executable,
            "-m",
            *(["coverage", "run", "--append", "-m"] if coverage else []),
            "unittest",
            "discover",
            "-s",
            str(ROOT / "packages" / name / "tests"),
            "-v",
        ],
        check=True,
    )
