"""Build independently installable source archives and wheels for every package."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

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
            "build",
            "--no-isolation",
            "--outdir",
            str(ROOT / "dist"),
            str(ROOT / "packages" / name),
        ],
        check=True,
    )
