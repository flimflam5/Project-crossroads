"""Extract the two public Ruins cells from the pinned HGSS world matrix and terrain NARC."""

import argparse
import hashlib
import json
import struct
from pathlib import Path


def blob_id(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def extract(matrix, terrain):
    matrix_id, terrain_id = map(blob_id, (matrix, terrain))
    assert matrix_id == "82e980aa3d42a210a6d748bceb518fd94901ad29"
    assert terrain_id == "33105ab54c804a33503fb52db0ffa93a4d38191a"
    width, height, headers_present, terrain_altitudes, name_length = matrix[:5]
    assert headers_present and terrain_altitudes
    total = width * height
    offset = 5 + name_length
    headers = struct.unpack_from(f"<{total}H", matrix, offset)
    models = struct.unpack_from(f"<{total}H", matrix, offset + 3 * total)
    offset = 16
    while terrain[offset : offset + 4] != b"GMIF":
        offset += struct.unpack_from("<I", terrain, offset + 4)[0]
    data_start = offset + 8
    cells = []
    for i, header in enumerate(headers):
        if header != 113:
            continue
        x, y = i % width, i // width
        start, end = struct.unpack_from("<II", terrain, 28 + models[i] * 8)
        record = terrain[data_start + start : data_start + end]
        grid_bytes, props_bytes = struct.unpack_from("<II", record)
        grid_start = 20 + struct.unpack_from("<H", record, 18)[0]
        assert grid_bytes == 2048 and props_bytes % 48 == 0
        permissions = struct.unpack_from("<1024H", record, grid_start)
        props_start = grid_start + grid_bytes
        props = []
        for j in range(props_start, props_start + props_bytes, 48):
            prop, dx, _, dz = struct.unpack_from("<4i", record, j)
            props.append([prop, dx / 65536 + 16, dz / 65536 + 16 + 32 * (y - 8)])
        cells.append(
            dict(cell=[x, y], model=models[i], permissions=permissions, props=props)
        )
    assert [cell["cell"] for cell in cells] == [[13, 8], [13, 9]]
    return dict(
        revision="6bf138d6035aa6b43d6f8f4132a12df70f86dcec",
        matrix=matrix_id,
        terrain=terrain_id,
        header_id=113,
        cells=cells,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("matrix", "terrain", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(
        json.dumps(
            extract(args.matrix.read_bytes(), args.terrain.read_bytes()), indent=2
        )
        + "\n"
    )
