#!/usr/bin/env python3
"""Independent layout, ID, walk/Surf and door checks for the original coast."""

from collections import deque
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = "1446865eb2a81489d5e3c8bf9f0fdf005f040c2c"
SURF_BEHAVIORS = {0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x17}
EXTERIORS = ("JohtoRoute40", "JohtoRoute41", "CianwoodCity")
CAVES = tuple(f"WhirlIslands_{i}F" for i in range(1, 5))
ROOMS = ("CianwoodCity_Residence", "CianwoodPharmacy", "CianwoodCity_Workshop", "CianwoodCity_Gym")
NAMES = (*EXTERIORS, *CAVES, *ROOMS)
ART = ROOT / "crossroads/johto/authoring/coast"


def disk(path):
    return json.loads((ROOT / path).read_text())


def previous(path):
    return json.loads(subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT))


def words(path):
    b = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(b)//2}H", b)


def adjacent(x, y):
    return ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def flood(start, candidate):
    seen = {start}
    queue = deque(seen)
    while queue:
        for point in adjacent(*queue.popleft()):
            if point in candidate and point not in seen:
                seen.add(point)
                queue.append(point)
    return seen


def tile_attributes():
    source=(ROOT/"src/data/tilesets/metatiles.h").read_text()
    headers=(ROOT/"src/data/tilesets/headers.h").read_text()
    tables=dict(re.findall(r'const u16 (gMetatileAttributes_\w+)\[\]\s*=\s*INCBIN_U16\("([^"]+)"\)',source))
    result={}
    for name, body in re.findall(r'const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}',headers,re.S):
        match=re.search(r'\.metatileAttributes\s*=\s*(\w+)',body)
        if match and match[1] in tables:
            result[name]=words(tables[match[1]])
    return result


def validate():
    digests = {
        "cianwood-established.bin": "264767a6b518ef084af0e338493e7b6042c6e6441a248b0f8e76ad9404f00321",
        "route40-olivine-seam.bin": "6ccfa26d7c99a4c742f49140656b0532e5e413c5ce7b3325cd05be3c263103c2",
    }
    for name, digest in digests.items():
        assert hashlib.sha256((ART / name).read_bytes()).hexdigest() == digest
    layouts = {l["id"]: l for l in disk("data/layouts/layouts.json")["layouts"]}
    previous_layouts = previous("data/layouts/layouts.json")["layouts"]
    assert [l["id"] for l in list(layouts.values())[:len(previous_layouts)]] == [
        l["id"] for l in previous_layouts
    ], "A historic layout ID shifted"
    groups = disk("data/maps/map_groups.json")
    old_groups = previous("data/maps/map_groups.json")
    for group in old_groups["group_order"]:
        assert groups[group][:len(old_groups[group])] == old_groups[group], group

    catalog = {}
    attributes = tile_attributes()
    for name in (*NAMES, "OlivineCity"):
        path = f"data/maps/{name}/map.json"
        current, old = disk(path), previous(path)
        l = layouts[current["layout"]]
        w, h = l["width"], l["height"]
        data = words(l["blockdata_filepath"])
        assert len(data) == w*h
        if name == "OlivineCity":
            assert current == old
            catalog[name] = current, l, data, set(), set()
            continue
        if name=="JohtoRoute40" and (ROOT/"data/maps/FrontierPromenade/map.json").exists():
            # The new public promenade appends one northern dry connection.
            # Both historical borders retain their order and offsets.
            old["connections"].append(dict(map="MAP_FRONTIER_PROMENADE",offset=0,direction="up"))
        assert current["layout"] == "LAYOUT_BLACK_LEDGER_COAST_" + old["layout"].removeprefix("LAYOUT_")
        assert old["layout"] in layouts
        for key in old:
            if key not in ("layout", "object_events", "bg_events"):
                assert current[key] == old[key], (name, key, "historic field changed")
        pool = [attributes[l[k]] for k in ("primary_tileset", "secondary_tileset")]
        actors = {(e["x"], e["y"]) for e in current["object_events"]}
        warps = {(e["x"], e["y"]) for e in current["warp_events"]}
        doors = {}
        dry, water = set(), set()
        for i, tile in enumerate(data):
            x, y = i % w, i // w
            metatile = tile & 1023
            mb = pool[metatile >= 512][metatile % 512] & 255
            point = (x, y)
            if point in warps:
                assert mb in (0x60, 0x61, 0x65, 0x69), (name, point, hex(mb))
                doors[point] = mb
            elif point in actors:
                assert tile & 0xfc00 == 0x3000, (name, point, "Actor on solid terrain")
            elif tile >> 12 == 3 and not tile & 0xc00:
                assert mb not in {0x60, 0x61, 0x62, 0x63, 0x64, 0x65, 0x69}, (name, point, "Stray door behavior")
                dry.add(point)
            elif tile >> 12 == 1 and not tile & 0xc00:
                assert mb in SURF_BEHAVIORS, (name, point, "Fake surfable ground", hex(mb))
                water.add(point)
        assert len(doors) == len(warps) and dry
        for x, y in (*warps, *actors, *((e["x"], e["y"]) for e in current["bg_events"])):
            assert any(p in dry for p in adjacent(x, y)), (name, (x,y), "No foot approach")
        if name not in EXTERIORS[:2]:
            assert flood(min(dry), dry) == dry, (name, "Disconnected dry ground")
        if name not in ROOMS:
            for p in water:
                if not any(q in dry for q in adjacent(*p)):
                    continue
                assert len(flood(p, water|dry)) > 10, (name, p, "isolated landing")
        catalog[name] = current, l, data, dry, water

    for name in CAVES:
        _, layout, blocks, _, _ = catalog[name]
        # Unused metatile zero is transparent and inherited primary pattern
        # in the native renderer. The opaque Cave tile owns the entire void.
        assert words(layout["border_filepath"]) == (0x0645,)*4
        assert 0x0645 in blocks and 0x0600 not in blocks

    city = catalog["CianwoodCity"][2]
    old_city = words("crossroads/johto/authoring/coast/cianwood-established.bin")
    footprints = ((8, 5, 4, 4), (8, 12, 8, 7), (28, 13, 4, 4),
                  (8, 28, 4, 4), (24, 34, 4, 4), (11, 34, 3, 3))
    for x, y, width, height in footprints:
        for row in range(y, y + height):
            assert city[row*48+x:row*48+x+width] == old_city[row*48+x:row*48+x+width]
    pharmacy = [city[(30+y)*48+(17+x)] for y in range(4) for x in range(4)]
    assert [word&1023 for word in pharmacy]==list(range(0x3E0,0x3F0))
    assert [i for i,word in enumerate(pharmacy) if not word&0xc00]==[13]
    assert attributes["gTileset_BlGymCianwoodSecondary"][0x3ED-512]&255==0x69
    assert catalog["CianwoodPharmacy"][0]["object_events"][1]["script"] == "Coast_CianwoodPharmacy_Clerk"
    stock = (ROOT/"data/maps/CianwoodPharmacy/scripts.inc").read_text().split("Coast_CianwoodPharmacy_Stock:\n")[1]
    assert set(re.findall(r"ITEM_[A-Z_]+",stock)) == {
        "ITEM_POKE_BALL", "ITEM_POTION", "ITEM_ANTIDOTE", "ITEM_PARALYZE_HEAL",
        "ITEM_ENERGY_POWDER", "ITEM_ENERGY_ROOT", "ITEM_HEAL_POWDER", "ITEM_REVIVAL_HERB",
    }

    # The Olivine camera buffer retains the old 3-column approach. Every
    # land square there can also reach the new Route 40 coast on foot.
    route = catalog["JohtoRoute40"]
    old_route = words("crossroads/johto/authoring/coast/route40-olivine-seam.bin")
    for y in range(48):
        assert route[2][y*32+29:y*32+32] == old_route[y*32+29:y*32+32]
    assert (14, 27) in flood((31, 26), route[3])
    # Both sea edges must connect their surf paths to real dry beach exits.
    r41 = catalog["JohtoRoute41"]
    assert {(x, 47) for x in (14,15,16,17,18)} <= route[4]
    assert {(x, 0) for x in (22,23,24,25,26)} <= r41[4]
    assert (0, 24) in r41[4] and (47, 22) in catalog["CianwoodCity"][4]
    reachable = flood((24, 0), r41[3] | r41[4])
    for warp in r41[0]["warp_events"]:
        point = warp["x"], warp["y"]+1
        assert point in r41[3] and point in reachable, (point, "Cave shelf unreachable")
    return set(NAMES)


if __name__ == "__main__":
    print("Original coast terrains, unchanged historic IDs, dry rooms and open Surf connections:", len(validate()), "PASS")
