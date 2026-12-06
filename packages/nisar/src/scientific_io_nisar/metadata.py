"""Extract original source metadata without host serialization dependencies."""


def raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    import h5py

    result = {}
    with h5py.File(file_path, "r") as source:
        result["/"] = {"attributes": dict(source.attrs)}

        def visit(name: str, item: object) -> None:
            """Describe every object without reading large image arrays.

            Args:
                name: Original HDF5 object path.
                item: Source group or dataset.
            """
            entry = {"attributes": dict(item.attrs)}
            if isinstance(item, h5py.Dataset):
                entry.update(shape=item.shape, dtype=str(item.dtype))
                if item.ndim < 2 and item.size <= 10000:
                    entry["value"] = item[()]
                else:
                    entry["values"] = (
                        "Not loaded: image data or large array; shape, type, and attributes shown"
                    )
            result[name] = entry

        source.visititems(visit)
    return result
