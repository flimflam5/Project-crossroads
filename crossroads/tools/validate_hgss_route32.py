#!/usr/bin/env python3
"""Verify the installed Route 32 against HGSS permissions and saved Violet geography."""

from collections import deque
import json
from pathlib import Path
import struct

from PIL import Image

from build_hgss_violet import neighbor_tiles
from johto_movement import next_position

ROOT = Path(__file__).resolve().parents[2]
ROUTE = "JohtoRoute32"
FIRST = ROUTE + "_PokemonCenter_1F"
BASEMENT = ROUTE + "_PokemonCenter_B1F"
GATE = ROUTE + "_AlphGate"
ROOMS = [FIRST, BASEMENT, GATE]
WIDTH, HEIGHT, NORTH = 32, 167, 7


def load(path):
    return json.loads((ROOT / path).read_text())


def words(path):
    raw = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(raw)//2}H", raw)


def header(name):
    return load(f"data/maps/{name}/map.json")


def check_seam(cells, private, layouts):
    contract = load("crossroads/hgss/contracts/violet-qa06.json")
    original = contract["maps"][ROUTE]["layout"]
    historical = layouts[original]
    assert (historical["width"], historical["height"]) == (28, 64)
    old_bytes = neighbor_tiles(
        ROUTE, bytes.fromhex(contract["route32_raw_hex"]), 28, 64
    )
    assert (ROOT / historical["blockdata_filepath"]).read_bytes() == old_bytes
    legacy = struct.unpack("<1792H", old_bytes)
    mids = set()
    for y in range(NORTH):
        for x in range(WIDTH):
            old = legacy[28 * y + min(x, 27)]
            assert cells[WIDTH * y + x] == old, ("Violet seam", x, y)
            mids.add(old & 1023)
    new = words(private + "/metatiles.bin")
    old = words("data/tilesets/primary/hgss_violet/metatiles.bin")
    old_attr = words("data/tilesets/primary/hgss_violet/metatile_attributes.bin")
    new_attr = words(private + "/metatile_attributes.bin")
    sheet = Image.open(ROOT / private / "tiles.png")
    original_sheet = Image.open(ROOT / "data/tilesets/primary/general/tiles.png")
    banks = set()
    for mid in mids:
        assert old_attr[mid] == new_attr[mid]
        assert old[mid * 8 : mid * 8 + 8] == new[mid * 8 : mid * 8 + 8]
        for ref in old[mid * 8 : mid * 8 + 8]:
            idx = ref & 1023
            x, y = idx % 16 * 8, idx // 16 * 8
            box = (x, y, x + 8, y + 8)
            assert sheet.crop(box).tobytes() == original_sheet.crop(box).tobytes()
            banks.add(ref >> 12)
    for bank in banks:
        fname = f"palettes/{bank:02}.pal"
        assert (ROOT / private / fname).read_bytes() == (
            ROOT / "data/tilesets/primary/general" / fname
        ).read_bytes()


def validate():
    route = header(ROUTE)
    layouts = {l["id"]: l for l in load("data/layouts/layouts.json")["layouts"]}
    groups = load("data/maps/map_groups.json")
    group, expansion = (
        groups["gMapGroup_CrossroadsOlivine"],
        groups["gMapGroup_CrossroadsJohtoExpansion"],
    )
    legacy = load("crossroads/hgss/contracts/violet-qa06.json")
    assert group.index(ROUTE) == legacy["groups"]["gMapGroup_CrossroadsOlivine"].index(
        ROUTE
    )
    last_ruins = (
        "RuinsOfAlph_NorthwestHiddenRoom"
        if "RuinsOfAlph_NorthwestHiddenRoom" in expansion
        else "RuinsOfAlph_HallEntrance"
    )
    first = expansion.index(last_ruins) + 1
    assert expansion[first : first + 3] == ROOMS, (first, expansion[first : first + 3])
    assert route["connections"] == [
        {"map": "MAP_VIOLET_CITY", "direction": "up", "offset": -9}
    ]
    assert {"map": route["id"], "direction": "down", "offset": 9} in header(
        "VioletCity"
    )["connections"]
    assert not any(
        c["map"] == route["id"] for c in header("RuinsOfAlph")["connections"] or []
    )

    layout = layouts[route["layout"]]
    assert layout["id"] == "LAYOUT_HGSS_JOHTO_ROUTE32"
    assert (layout["width"], layout["height"]) == (WIDTH, HEIGHT)
    assert (WIDTH + 14) * (HEIGHT + 14) <= 10240
    cells = words(layout["blockdata_filepath"])
    assert len(cells) == WIDTH * HEIGHT and max(t & 1023 for t in cells) < 512
    private = "data/tilesets/primary/hgss_route32"
    check_seam(cells, private, layouts)
    attrs = words(private + "/metatile_attributes.bin")
    ref = load("crossroads/hgss/canonical_events/johto-outdoor-geometry.json")["areas"][
        "MAP_ROUTE_32"
    ]
    assert ref["dimensions"] == [32, 160]
    # Two new collision cells are the gate's GBA side wall. The last eight
    # source-matrix tiles lie across the water outside this route's landmass.
    extra_solids = {(6, 3), (6, 4)} | {(x, 159) for x in range(23, 31)}
    all_overrides = set()
    for chunk in ref["cells"]:
        for i, permission in enumerate(chunk["permissions"]):
            x, y = i % 32 + chunk["x"] * 32, i // 32 + chunk["y"] * 32
            tile = cells[(y + NORTH) * WIDTH + x]
            behavior = attrs[tile & 1023] & 255
            solid = bool(tile & 0xC00)
            if (x, y) == (20, 130):
                assert permission == 0x8069 and not solid and behavior == 0x60
            elif not permission & 0x8000 and solid:
                all_overrides.add((x, y))
            else:
                assert solid == bool(permission & 0x8000) and ((tile >> 12) == 1) == (
                    permission == 0x15
                ), (x, y, hex(permission), hex(tile))
            if permission == 0x15:
                assert behavior == 0x15, ("Surf", x, y, behavior)
            elif permission == 2 and not 79 <= y <= 83:
                assert behavior == 2, ("tall grass", x, y)
            elif permission in (0x8038, 0x803B, 0x803E):
                assert behavior == (0x38 if permission == 0x8038 else 0x3B), (
                    "ledge",
                    x,
                    y,
                )
    assert all_overrides == extra_solids, all_overrides ^ extra_solids

    by_id = {
        header(n)["id"]: header(n)
        for n in (ROUTE, *ROOMS, "UnionCave_1F", "RuinsOfAlph")
    }
    from_map = [
        (14, 149, "MAP_UNION_CAVE_1_F", 1),
        (6, 12, header(GATE)["id"], 2),
        (6, 13, header(GATE)["id"], 0),
        (20, 137, header(FIRST)["id"], 0),
    ]
    assert [
        (w["x"], w["y"], w["dest_map"], int(w["dest_warp_id"]))
        for w in route["warp_events"]
    ] == from_map
    for w, behavior in zip(route["warp_events"], (0x60, 0x63, 0x63, 0x60)):
        assert (attrs[cells[w["y"] * WIDTH + w["x"]] & 1023] & 255) == behavior
    for name in (*ROOMS, ROUTE):
        m = header(name)
        for w in m["warp_events"]:
            dest = by_id[w["dest_map"]]["warp_events"][int(w["dest_warp_id"])]
            assert dest["dest_map"] == m["id"], (name, w, dest)
    ruins = header("RuinsOfAlph")
    gate = header(GATE)
    for idx, aisle in ((3, 3), (4, 1), (5, 5)):
        w = ruins["warp_events"][idx]
        back = gate["warp_events"][aisle]
        assert (w["dest_map"], int(w["dest_warp_id"])) == (gate["id"], aisle)
        assert (back["dest_map"], int(back["dest_warp_id"])) == (ruins["id"], idx)
    native = {e["script"]: (e["x"], e["y"]) for e in route["object_events"]}
    assert native["Route32_CutTree"] == (14, 39) and native["Route32_SmashRock"] == (
        23,
        158,
    )
    assert (
        len(route["object_events"]) <= 16
        and route["object_events"][0]["script"]
        == legacy["maps"][ROUTE]["object_events"][0]["script"]
    )

    # Ignore all warps during the local flood. The party must be able to
    # stand one step away from each side without teleporting via another map.
    occupied = {
        (p["x"], p["y"])
        for group in ("object_events", "warp_events", "bg_events")
        for p in route[group]
    }
    land = {
        (i % WIDTH, i // WIDTH)
        for i, v in enumerate(cells)
        if not v & 0xC00 and v >> 12 == 3
    } - occupied

    def behavior(x, y):
        return (
            attrs[cells[y * WIDTH + x] & 1023] & 255
            if 0 <= x < WIDTH and 0 <= y < HEIGHT
            else None
        )

    start = (14, 0)
    queue = deque([start])
    reach = {start}
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            step = next_position(x, y, dx, dy, behavior)
            if step in land and step not in reach:
                queue.append(step)
                reach.add(step)
    assert {(7, 12), (7, 13), (14, 150), (20, 138), (20, 117)} <= reach
    mask = (ROOT / "data/layouts/HgssJohtoRoute32/safe_continue.bin").read_bytes()
    for i, value in enumerate(mask):
        x, y = i % WIDTH, i // WIDTH
        if (x, y) in reach:
            expected = 5
        elif (x, y) in occupied or cells[i] & 0xC00:
            expected = 0
        elif (cells[i] >> 12) == 1:
            expected = 2
        else:
            expected = 1
        assert expected == value, (x, y, value, expected)
    print(
        "PASS Route 32 reference terrain, 660 Surf cells, shared Violet seams, directed land access, migration mask and width-matched return doors."
    )
    return {ROUTE, *ROOMS}


if __name__ == "__main__":
    validate()
