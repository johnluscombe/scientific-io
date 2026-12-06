"""Install built local wheels and their declared third-party dependencies."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
names = ("core", "raster", "arrays", "capella", "nga", "nasa-airborne", "nisar")
wheels = [
    ROOT
    / "dist"
    / f"scientific_io_{name.replace('-', '_')}-0.1.0-py3-none-any.whl"
    for name in names
]
for wheel in wheels:
    if not wheel.is_file():
        raise SystemExit(f"Missing {wheel}; run scripts/build.py first")
subprocess.run(
    [sys.executable, "-m", "pip", "install", *sys.argv[1:], *map(str, wheels)],
    check=True,
)
