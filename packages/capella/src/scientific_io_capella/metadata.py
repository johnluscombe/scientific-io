"""Read original embedded raster metadata without display formatting."""


def raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    import rasterio

    with rasterio.open(file_path) as source:
        result = {
            "profile": dict(source.profile),
            "tags": {
                ns or "default": source.tags(ns=ns)
                for ns in [None, *source.tag_namespaces()]
            },
            "bands": {
                str(i): {
                    "tags": {
                        ns or "default": source.tags(i, ns=ns)
                        for ns in [None, *source.tag_namespaces(i)]
                    },
                    "description": source.descriptions[i - 1],
                }
                for i in range(1, source.count + 1)
            },
        }
    return result
