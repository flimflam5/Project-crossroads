"""Check Route 36 against the original permission mesh and independent portal anchors."""

from collections import deque
import json
from pathlib import Path
import struct
from build_hgss_violet import neighbor_tiles

ROOT = Path(__file__).resolve().parents[2]
NAME = "JohtoRoute36"
WEST = NAME + "_ParkGate"
SOUTH = NAME + "_AlphGate"


def load(path):
    return json.loads((ROOT / path).read_text())


def read16(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


def reachable(start, positions):
    seen = {start}
    todo = deque([start])
    while todo:
        x, y = todo.popleft()
        for nxt in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nxt in positions and nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return seen


def validate():
    names = (
        NAME,
        WEST,
        SOUTH,
        "JohtoRoute35",
        "NationalPark",
        "VioletCity_WestGate",
        "RuinsOfAlph",
        "JohtoRoute37",
    )
    headers = {n: load(f"data/maps/{n}/map.json") for n in names}
    byid = {h["id"]: h for h in headers.values()}
    layout = {l["id"]: l for l in load("data/layouts/layouts.json")["layouts"]}
    r = headers[NAME]
    stage = layout[r["layout"]]
    w, h = stage["width"], stage["height"]
    assert (w, h) == (102, 32) and r["layout"] == "LAYOUT_HGSS_ROUTE36"
    cells = read16(stage["blockdata_filepath"])
    assert len(cells) == w * h and (w + 14) * (h + 14) <= 10240
    ref = load("crossroads/hgss/canonical_events/johto-outdoor-geometry.json")["areas"][
        "MAP_ROUTE_36"
    ]
    assert ref["dimensions"] == [96, 32]
    mesh = {
        (32 * c["x"] + i % 32, i // 32): v
        for c in ref["cells"]
        for i, v in enumerate(c["permissions"])
    }
    public = reachable((95, 22), {p for p, v in mesh.items() if not v & 0x8000})
    signs = {(25, 11), (75, 24), (89, 20)}
    dry = {(i % w, i // w) for i, v in enumerate(cells) if not v & 0xC00}
    assert dry == public - signs, sorted(dry ^ (public - signs))
    objects = {(o["x"], o["y"]) for o in r["object_events"]}
    assert objects <= dry and (83, 21) in objects and (30, 9) in objects
    assert reachable((95, 22), dry - objects) == dry - objects
    pri = read16("data/tilesets/primary/route36_gate_buffer/metatile_attributes.bin")
    sec = read16("data/tilesets/secondary/hns_routes30_31/metatile_attributes.bin")

    def behavior(x, y):
        tile = cells[y * w + x] & 1023
        return (pri[tile] if tile < 512 else sec[tile - 512]) & 255

    for p in dry:
        if mesh[p] == 2:
            assert behavior(*p) == 2, ("grass", p)
        assert cells[p[1] * w + p[0]] >> 12 == 3
    ds = {(w["x"], w["y"]) for w in ref["warps"]}
    installed = [(e["x"], e["y"]) for e in r["warp_events"]]
    assert set(installed[:6]) == ds
    assert [behavior(*p) for p in installed] == [
        0x62,
        0x62,
        0x63,
        0x63,
        0x65,
        0x65,
        0x65,
        0x65,
    ]
    for n in (NAME, WEST, SOUTH):
        m = headers[n]
        room = layout[m["layout"]]
        room_cells = read16(room["blockdata_filepath"])
        for i, event in enumerate(m["warp_events"]):
            x, y = event["x"], event["y"]
            assert not room_cells[y * room["width"] + x] & 0xC00
            target = byid[event["dest_map"]]
            opposite = target["warp_events"][int(event["dest_warp_id"])]
            assert opposite["dest_map"] == m["id"], (n, i, target["name"], opposite)
    assert [
        int(e["dest_warp_id"]) for e in headers["NationalPark"]["warp_events"][:3]
    ] == [3, 1, 5]
    assert [
        (e["x"], e["y"], int(e["dest_warp_id"]))
        for e in headers["RuinsOfAlph"]["warp_events"][7:9]
    ] == [(14, 5, 1), (15, 5, 1)]
    assert r["connections"] == [
        dict(map="MAP_JOHTO_ROUTE37", direction="up", offset=25)
    ]
    assert (
        dict(map=r["id"], direction="down", offset=-25)
        in headers["JohtoRoute37"]["connections"]
    )
    hist = load("crossroads/hgss/contracts/violet-qa06.json")
    old = layout[hist["maps"][NAME]["layout"]]
    expected = neighbor_tiles(
        NAME, bytes.fromhex(hist["route36_raw_hex"]), old["width"], old["height"]
    )
    assert (ROOT / old["blockdata_filepath"]).read_bytes() == expected
    return len(public), len(dry), len(dry - objects)


if __name__ == "__main__":
    print(
        "Route 36 source component, installed dry tiles, and unoccupied connected floor",
        validate(),
    )
