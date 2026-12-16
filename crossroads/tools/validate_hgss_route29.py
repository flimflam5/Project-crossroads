"""Check each physical Route 29 gate leaf, both approaches and the east/west path."""

import json
from collections import deque

from PIL import Image
from build_hgss_route29 import (
    WIDTH,
    HEIGHT,
    ROUTE,
    NORTH,
    GATE_FRONT,
    GATE_REAR,
    ROOT,
    FRONT_ID,
    REAR_ID,
    front_tiles,
)
from build_route29_gate import ART_PATH, NAME as GATE, MAP_ID, portal
from build_hgss_route31_assets import shorts, OUT, ground_cell
from johto_movement import next_position


def main():
    m = {
        n: json.loads((ROOT / f"data/maps/{n}/map.json").read_text())
        for n in (ROUTE, NORTH, GATE, "CherrygroveCity", "NewBarkTown")
    }
    layouts = {
        l["id"]: l
        for l in json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]
    }
    # Both the Route 29 and Route 36 Alph gatehouses use this primary bank.
    # An opaque tile in slot zero masks the whole screen behind idle BG0.
    with Image.open(ROOT / ART_PATH / "tiles.png") as sheet:
        assert sheet.crop((0, 0, 8, 8)).getextrema() == (0, 0), (
            "Unused BG0 window cells must be transparent in the shared gatehouse tileset."
        )
    route = layouts[FRONT_ID]
    north = layouts[REAR_ID]
    gate = layouts[m[GATE]["layout"]]
    cells = shorts(ROOT / route["blockdata_filepath"])
    assert list(cells) == front_tiles() and len(cells) == WIDTH * HEIGHT
    attrs = [
        shorts(ROOT / "data/tilesets/primary/general/metatile_attributes.bin"),
        shorts(ROOT / OUT / "metatile_attributes.bin"),
    ]

    def behavior(x, y):
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            return None
        tile = cells[y * WIDTH + x] & 1023
        return attrs[tile // 512][tile % 512] & 255

    occupied = {(o["x"], o["y"]) for o in m[ROUTE]["object_events"]}
    assert occupied == {
        (32, 20),
        (50, 26),
        (46, 8),
        (24, 11),
        (20, 8),
        (53, 17),
        (43, 21),
    }
    for y in range(14,18):
        for x in range(7):
            assert cells[y*WIDTH+x] == (0x3000|ground_cell(0xdc))
    assert attrs[1][ground_cell(0xdc)-512]>>12==1
    dry = (
        {(i % WIDTH, i // WIDTH) for i, z in enumerate(cells) if not z & 0xC00}
        - set(GATE_FRONT)
        - occupied
    )
    seen = {(0, 14)}
    q = deque(seen)
    while q:
        x, y = q.popleft()
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            z = next_position(x, y, dx, dy, behavior)
            if z in dry and z not in seen:
                seen.add(z)
                q.append(z)
    assert (
        seen == dry
        and set((x, y + 1) for x, y in GATE_FRONT) <= seen
        and (95, 14) in seen
    )
    assert m[ROUTE]["warp_events"] == [portal(x, y, MAP_ID, 0) for x, y in GATE_FRONT]
    assert m[NORTH]["warp_events"][1:] == [
        portal(x, y, MAP_ID, 1) for x, y in GATE_REAR
    ]
    assert [w["dest_map"] for w in m[GATE]["warp_events"]] == [
        m[ROUTE]["id"],
        m[NORTH]["id"],
    ]
    assert all(w["map"] != m[NORTH]["id"] for w in m[ROUTE]["connections"])
    for x, y in GATE_FRONT:
        assert cells[y * WIDTH + x] >> 10 == 12 and behavior(x, y) == 0x60
    rear = shorts(ROOT / north["blockdata_filepath"])
    for x, y in GATE_REAR:
        z = rear[y * north["width"] + x]
        assert z >> 10 == 12 and attrs[1][(z & 1023) - 512] & 255 == 0x65
        assert rear[(y - 1) * north["width"] + x] >> 10 == 12
    ga = shorts(
        ROOT / "data/tilesets/primary/johto_route29_gate/metatile_attributes.bin"
    )
    gc = shorts(ROOT / gate["blockdata_filepath"])
    w = gate["width"]
    # Pin the actual pot tops and bases, including the four cells that
    # previously let Joe stand inside the planter. The side aisle is floor.
    pots = {(0, 3), (2, 3), (9, 3), (10, 3),
            (0, 4), (2, 4), (9, 4), (10, 4),
            (0, 11), (2, 11), (9, 11), (10, 11),
            (0, 12), (2, 12), (9, 12), (10, 12)}
    assert all(gc[y * w + x] & 0xC00 for x, y in pots)
    assert all(not gc[y * w + 8] & 0xC00 for y in (4, 11))
    open_room = {(i % w, i // w) for i, v in enumerate(gc) if not v & 0xC00}
    reachable = {(5, 12)}
    todo = deque(reachable)
    while todo:
        x, y = todo.popleft()
        for pt in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if pt in open_room - reachable:
                todo.append(pt)
                reachable.add(pt)
    assert (5, 2) in reachable and open_room == reachable
    alph = json.loads((ROOT / "data/maps/JohtoRoute36_AlphGate/map.json").read_text())
    assert alph["layout"] == gate["id"], "Alph gate must share the corrected footprint"
    for y in (2, 12):
        assert gc[y * w + 5] >> 10 == 12
    assert ga[gc[8 * w + 2] & 1023] & 255 == 0x80
    print(
        f"PASS {len(seen)} reachable dry cells, gate and both route returns, full exterior widths, counter."
    )


if __name__ == "__main__":
    main()
