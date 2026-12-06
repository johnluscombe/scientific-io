"""Extract original source metadata without host serialization dependencies."""


def sicd_raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    from sarpy.io.complex.sicd import SICDDetails

    details = SICDDetails(str(file_path))
    try:
        extensions = []
        for i in range(len(details.des_segment_sizes)):
            payload = details.get_des_bytes(i)
            try:
                extensions.append(payload.decode("utf8"))
            except UnicodeDecodeError:
                extensions.append(payload)
        return {
            "NITF file header": details.nitf_header.to_json(),
            "Image headers": [
                header.to_json() for header in details.img_headers
            ],
            "Data extensions": extensions,
        }
    finally:
        details.close()


def sidd_raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    from sarpy.io.product.sidd import SIDDDetails

    details = SIDDDetails(str(file_path))
    try:
        extensions = []
        for i in range(len(details.des_segment_sizes)):
            payload = details.get_des_bytes(i)
            try:
                extensions.append(payload.decode("utf8"))
            except UnicodeDecodeError:
                extensions.append(payload)
        return {
            "NITF file header": details.nitf_header.to_json(),
            "Image headers": [
                header.to_json() for header in details.img_headers
            ],
            "Data extensions": extensions,
        }
    finally:
        details.close()


def cphd_raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    from sarpy.io.phase_history.cphd import CPHDDetails

    details = CPHDDetails(file_path)
    try:
        return {
            "format": "xml",
            "content": details.get_cphd_bytes().decode("utf8"),
        }
    finally:
        details.close()


def crsd_raw_metadata(file_path: str) -> dict:
    """Extract embedded metadata without generating a display preview.

    Args:
        file_path: Local source product.
    """
    import sarkit.crsd as crsd

    with open(file_path, "rb") as source:
        _, header = crsd.read_file_header(source)
        source.seek(int(header["XML_BLOCK_BYTE_OFFSET"]))
        xml = source.read(int(header["XML_BLOCK_SIZE"]))
    return {"format": "xml", "content": xml.decode("utf8")}
