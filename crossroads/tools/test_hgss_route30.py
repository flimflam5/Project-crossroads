"""Check the generated Route 30, its two facades, public paths and surf ponds."""

import json
import struct
from build_hgss_route30 import (
    APRICORN_TREES,
    CUT_TREE,
    DOORS,
    HEIGHT,
    LAYOUT,
    OFFSETS,
    RESIDENT,
    ROOT,
    ROUTE,
    SIGNS,
    WIDTH,
    public_mask,
    render,
)
from build_hgss_route31_assets import project_cell


def main():
    directory = ROOT / "data/layouts/HgssRoute30"
    cells = struct.unpack("<3072H", (directory / "map.bin").read_bytes())
    assert tuple(render(project_cell)) == cells
    mask = (directory / "safe_continue.bin").read_bytes()
    assert mask == public_mask(cells)
    area = json.loads((ROOT / f"data/maps/{ROUTE}/map.json").read_text())
    assert area["layout"] == LAYOUT
    assert [(e["x"], e["y"], e["dest_map"]) for e in area["warp_events"]] == list(DOORS)
    assert all(e["dest_warp_id"] == "0" for e in area["warp_events"])
    assert [(e["x"], e["y"]) for e in area["object_events"]] == [
        RESIDENT,
        *APRICORN_TREES,
        CUT_TREE,
    ]
    assert [(e["x"], e["y"], e["script"]) for e in area["bg_events"]] == list(SIGNS)
    attrs = (
        ROOT / "data/tilesets/secondary/hns_routes30_31/metatile_attributes.bin"
    ).read_bytes()

    def at(x, y):
        return cells[y * WIDTH + x]

    # A live tree cannot occupy the left jamb or cover a house window.
    assert at(9,67) == 0x3000 | project_cell(1)
    assert at(9,67) == 0x3000 | project_cell(1), "Apricorn tree base must sit on its own grass"
    for x, y, _ in DOORS:
        tile = at(x, y) & 1023
        assert struct.unpack_from("<H", attrs, (tile - 512) * 2)[0] & 255 == 0x60
        assert at(x, y) & 0xFC00 == 0x3000 and mask[(y + 1) * WIDTH + x] == 5
        assert at(x - 1, y) & 0xC00 and at(x + 1, y) & 0xC00
    assert all(mask[x] == 5 for x in (6, 7, 8))
    assert [i for i in range(WIDTH) if mask[(HEIGHT - 1) * WIDTH + i] == 5] == [3, 4, 5]
    assert {c["map"]: c["offset"] for c in area["connections"]} == {**OFFSETS, "MAP_CHERRYGROVE_CITY": -32}
    for c in area["connections"]:
        dest = {
            "MAP_CHERRYGROVE_CITY": "CherrygroveCity",
            "MAP_JOHTO_ROUTE31": "JohtoRoute31",
        }[c["map"]]
        neighbor = json.loads((ROOT / f"data/maps/{dest}/map.json").read_text())
        assert [
            k["offset"] for k in neighbor["connections"] if k["map"] == area["id"]
        ] == [-c["offset"]]
    print(
        f"Route 30: {mask.count(5)} connected dry tiles, {mask.count(2)} Surf tiles, both house doors, actors, signs and reciprocal border offsets PASS"
    )


if __name__ == "__main__":
    main()
