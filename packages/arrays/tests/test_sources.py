"""Scientific array inspection and plane reads require no GUI or host descriptors."""

from pathlib import Path
import tempfile
import unittest

import h5py
import numpy as np
from scipy.io import savemat

from scientific_io_arrays.sources import inspect_source
from scientific_io_arrays.plane import ArrayReader


class ArrayTests(unittest.TestCase):
    def test_supported_containers_preserve_selected_source_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            values = np.arange(24, dtype="float32").reshape(4, 6)
            np.save(root / "source.npy", values)
            np.savez(root / "source.npz", measurement=values)
            np.savetxt(root / "source.csv", values, delimiter=",")
            savemat(root / "source.mat", {"measurement": values})
            with h5py.File(root / "source.h5", "w") as source:
                source["measurement"] = values
            values.tofile(root / "source.bin")
            for file in sorted(root.iterdir()):
                with self.subTest(file=file.name):
                    info = inspect_source(str(file))
                    datasets = [
                        item for item in info.datasets if item.supported
                    ]
                    config = dict(
                        source=str(file),
                        format=info.format,
                        dataset=datasets[0].name if datasets else "",
                        shape=[4, 6],
                        rowAxis=0,
                        columnAxis=1,
                        indices=[0, 0],
                        dtype="float32",
                        byteOrder="little",
                        offset=0,
                        delimiter=",",
                        headerRows=0,
                        csvLayout="matrix",
                    )
                    reader = ArrayReader(config)
                    try:
                        np.testing.assert_array_equal(
                            reader.read(slice(1, 4, 2), slice(2, 6, 2)),
                            [[8, 10], [20, 22]],
                        )
                    finally:
                        reader.close()

    def test_numpy_objects_are_not_loaded_as_numeric_data(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "objects.npy"
            np.save(source, np.array([{"unsafe": "object"}], dtype=object))
            with self.assertRaisesRegex(ValueError, "objects"):
                inspect_source(str(source))


if __name__ == "__main__":
    unittest.main()
