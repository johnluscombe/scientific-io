"""Generate small, explicitly synthetic JPL integrated AIRSAR products."""

from pathlib import Path
import numpy as np


def block(count, fields):
    """Encode exact 50-byte, right-justified ASCII header fields."""
    result = [" " * 50 for _ in range(count)]
    for number, (label, value) in fields.items():
        descriptor = label + " = "
        result[number - 1] = descriptor + str(value).rjust(50 - len(descriptor))
    return "".join(result).encode("ascii")


def write_airsar(directory, kind="polsar", width=16, height=12):
    """Write a deterministic product with padded image records and explicit offsets."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    suffix = {
        "polsar": ".dat",
        "topsar": ".datgr",
        "elevation": ".demi2",
        "VV": ".vvi2",
        "incidence": ".incgr",
        "correlation": ".corgr",
    }[kind]
    compressed = kind in ("polsar", "topsar")
    size = 10 if compressed else 2 if kind in ("elevation", "VV") else 1
    encoding = (
        "COMPRESSED" if compressed else "INTEGER*2" if size == 2 else "BYTE"
    )
    record = width * size + 8
    offset = 8000
    main = block(
        20,
        {
            1: ("RECORD LENGTH IN BYTES", record),
            2: ("NUMBER OF HEADER RECORDS", 3),
            3: ("NUMBER OF SAMPLES PER RECORD", width),
            4: ("NUMBER OF LINES IN IMAGE", height),
            5: ("NUMBER OF BYTES PER SAMPLE", size),
            7: ("DATA TYPE", encoding),
            8: ("RANGE PROJECTION", "SLANT" if kind == "polsar" else "GROUND"),
            9: ("RANGE PIXEL SPACING (METERS)", 5),
            10: ("AZIMUTH PIXEL SPACING (METERS)", 10),
            13: ("BYTE OFFSET OF FIRST DATA RECORD", offset),
            14: ("BYTE OFFSET OF PARAMETER HEADER", 1000),
            15: ("LINE FORMAT OF DATA", "RANGE"),
            16: ("BYTE OFFSET OF CALIBRATION HEADER", 0),
            17: (
                "BYTE OFFSET OF DEM HEADER",
                6000 if kind == "elevation" else 0,
            ),
        },
    )
    parameters = block(
        100,
        {
            1: ("NAME OF HEADER", "PARAMETER"),
            2: ("SITE NAME", "SYNTHETIC TEST ONLY"),
            7: ("FREQUENCY", "L"),
            9: ("CCT TYPE", "CM" if kind == "polsar" else "TS"),
        },
    )
    dem = (
        block(
            21,
            {
                1: ("NAME OF HEADER", "DEM"),
                7: ("ELEVATION INCREMENT (M)", 0.5),
                8: ("ELEVATION OFFSET (M)", 100),
            },
        )
        if kind == "elevation"
        else b""
    )
    path = directory / ("synthetic-" + kind + suffix)
    with path.open("wb") as output:
        output.write(main + parameters + dem)
        output.write(b" " * (offset - output.tell()))
        for row in range(height):
            if compressed:
                values = np.zeros((width, 10), dtype="i1")
                values[:, 0] = row % 4
                values[:, 1] = np.arange(width) % 127
                values[:, 2:] = [20, -30, 40, -50, 60, 25, -15, 35]
            else:
                values = (np.arange(width) + row * width).astype(
                    ">i2" if size == 2 else "u1"
                )
                if kind == "elevation":
                    values = (values - 20).astype(">i2")
            output.write(values.tobytes())
            output.write(b"\0" * 8)
    return path


if __name__ == "__main__":
    import sys

    for kind in (
        "polsar",
        "topsar",
        "elevation",
        "VV",
        "incidence",
        "correlation",
    ):
        print(write_airsar(sys.argv[1], kind, width=64, height=48))
