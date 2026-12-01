"""Check Route 32's route-specific occupancy, services, exit mats and gate aisles."""
from collections import deque
import json
from pathlib import Path
import struct

from build_hgss_route32_center import BASEMENT, BASEMENT_ID, FIRST, FIRST_ID, center_heal, center_maps
from build_hgss_route32_gate import GATE, gate_map

ROOT = Path(__file__).resolve().parents[2]


def word_data(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data)//2}H", data)


def check_room(header, layout, start, service_approaches):
    tiles = word_data(layout["blockdata_filepath"])
    width, height = layout["width"], layout["height"]
    occupied = {(e["x"], e["y"]) for e in header["object_events"]}
    clear = {(x, y) for y in range(height) for x in range(width)
             if not tiles[y * width + x] & 0xC00}
    assert occupied <= clear, (header["name"], occupied - clear)
    ends = {(w["x"], w["y"]) for w in header["warp_events"]}
    assert not ends & occupied and ends <= clear
    dry = clear - occupied - ends
    assert start in dry
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for point in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
            if point in dry and point not in seen:
                seen.add(point)
                queue.append(point)
    for x, y in ends:
        assert any(p in seen for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))), (header["name"],x,y)
    assert set(service_approaches) <= seen, (header["name"],set(service_approaches) - seen)
    return tiles


def validate():
    layouts = {l["id"]:l for l in json.loads((ROOT/"data/layouts/layouts.json").read_text())["layouts"]}
    maps = center_maps([3])
    maps[GATE] = gate_map([1,2], [3,4,5])
    for name, (header, scripts) in maps.items():
        directory = ROOT / "data/maps" / name
        assert json.loads((directory / "map.json").read_text()) == header, (name, "stale room events")
        assert (directory / "scripts.inc").read_text() == scripts, (name, "stale room scripts")
    first, script = maps[FIRST]
    basement, _ = maps[BASEMENT]
    gate, _ = maps[GATE]
    # Occupied cells are removed from the walk graph. Both nurse and PC
    # approaches must be reachable without first stepping through another warp.
    data = check_room(first, layouts[first["layout"]], (8,18),
                      [(8,13),(12,11),(4,16),(12,13),(2,18),(2,4),(6,4),(11,4)])
    check_room(basement, layouts[basement["layout"]], (13,10), [(4,6),(8,6),(12,6)])
    gate_tiles = check_room(gate, layouts[gate["layout"]], (2,7), [(9,7),(6,7),(3,7),(9,6)])
    assert data[10*17+12] & 1023 == 4
    assert word_data("data/tilesets/primary/building/metatile_attributes.bin")[4] & 255 == 0x83
    assert word_data("data/tilesets/secondary/hgss_center_reception/metatile_attributes.bin")[(data[12*17+8] & 1023) - 512] & 255 == 0x80
    heal = center_heal(20,137)
    assert (heal["x"],heal["y"],heal["respawn_x"],heal["respawn_y"]) == (20,138,8,13)
    assert heal["respawn_map"] == FIRST_ID
    assert heal["respawn_npc"] == first["object_events"][0]["local_id"]
    assert "setrespawn " + heal["id"] in script and "call Common_EventScript_PkmnCenterNurse" in script
    assert [(w["dest_map"], w["dest_warp_id"]) for w in first["warp_events"]] == [
        ("MAP_JOHTO_ROUTE32","3"),("MAP_JOHTO_ROUTE32","3"),(BASEMENT_ID,"0")]
    assert basement["warp_events"][0]["dest_map"] == FIRST_ID and basement["warp_events"][0]["dest_warp_id"] == "2"
    cells = {(e["x"],e["y"]):e for e in gate["warp_events"]}
    # All six visibly open hall cells have exits, including the alias bottom row.
    for x, dest, anchors in [(10,"MAP_JOHTO_ROUTE32",["1","2","2"]),(1,"MAP_RUINS_OF_ALPH",["3","4","5"])]:
        for y, idx in zip((6,7,8), anchors):
            assert gate_tiles[y*12+x] == 0x33aa
            assert (cells[(x,y)]["dest_map"], cells[(x,y)]["dest_warp_id"]) == (dest, idx)
    print("PASS Route 32 Center staff/visitors, nurse/PC approaches, whiteout, both door mats, reciprocal stairs and six gate aisle warps")


if __name__ == "__main__":
    validate()
