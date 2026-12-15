"""Validate original woodland paths, preserved thresholds and public interiors."""
import json
from collections import deque
from pathlib import Path
import struct

from build_johto_forest import (AZALEA, DAYCARE, FOREST, GATE, OWNED, PARK,
                               PARK_ROAD, PAVILION, RANCH, RESIDENCE,
                               WELL_DEEP, WELL_TOP, WORKSHOP)
from johto_original_maps import baseline_file, baseline_header
from build_johto_woodgate import LODGE
from build_johto_athletics import CITY_GATE, PARK_GATE

ROOT = Path(__file__).resolve().parents[2]
EXTERIOR = (AZALEA, FOREST, RANCH, PARK_ROAD, PARK)
SWIM_MAPS = (FOREST, RANCH, PARK_ROAD, PARK, WELL_TOP, WELL_DEEP)
EXISTING = (AZALEA, FOREST, RANCH, PARK_ROAD, PARK, WELL_TOP, WELL_DEEP, RESIDENCE, WORKSHOP)
ADJACENT = ("GoldenrodCity", "JohtoRoute33", "JohtoRoute36", "JohtoRoute36_ParkGate",
            "AzaleaTown_Gym", "AzaleaTown_CharcoalKiln", "AzaleaTown_PokemonCenter_1F",
            "AzaleaTown_Mart", CITY_GATE, PARK_GATE)
TILE_BANKS = {
    "gTileset_BlGymAzaleaPrimary": ("primary", "bl_gym_azalea"),
    "gTileset_BlGymAzaleaSecondary": ("secondary", "bl_gym_azalea"),
    "gTileset_HgssRoute36GateBuffer": ("primary", "route36_gate_buffer"),
    "gTileset_General": ("primary", "general"),
    "gTileset_Cave": ("secondary", "cave"),
    "gTileset_WesternCity": ("secondary", "western_city"),
    "gTileset_Building": ("primary", "building"),
    "gTileset_WesternInteriors": ("secondary", "western_interiors"),
}


def read_header(name):
    return json.loads((ROOT / "data/maps" / name / "map.json").read_text())


def unpack(blob):
    return struct.unpack(f"<{len(blob) // 2}H", blob)


def near(point):
    x, y = point
    return ((x-1, y), (x+1, y), (x, y-1), (x, y+1))


def visit(points, seed):
    seen = {seed}
    pending = deque([seed])
    while pending:
        for pt in near(pending.popleft()):
            if pt in points and pt not in seen:
                pending.append(pt)
                seen.add(pt)
    return seen


def verify_accepted_azalea(maps, layouts, legacy_layouts):
    current = maps[AZALEA]
    old = baseline_header(AZALEA)
    current_layout = layouts[current["layout"]]
    old_layout = legacy_layouts[old["layout"]]
    map_cells = unpack((ROOT / current_layout["blockdata_filepath"]).read_bytes())
    original = unpack(baseline_file(old_layout["blockdata_filepath"]))
    allowed = {(x, y) for bx,by in ((7,6),(14,6),(7,16),(14,16),(28,16),(35,16),
                (7,26),(14,26),(28,26),(35,26),(7,36),(14,36),(28,36),(35,36))
               for x in range(bx,bx+2) for y in range(by,by+4)}
    allowed |= {(x, y) for x in range(4,12) for y in range(14,21)}
    allowed |= {(27,7),(27,8),(30,8),(30,9)}
    allowed |= {(x, y) for x in range(37,41) for y in range(28,32)}
    width = current_layout["width"]
    for x,y in ((22,5),(33,9),(8,10),(32,30)):
        for xx in range(x,x+4):
            i=y*width+xx
            assert original[i]>>12 == 3 and map_cells[i] == 0x400|(original[i]&1023)
            allowed.add((xx,y))
    for row,left,right in ((30,9,12),(31,8,13),(32,8,13)):
        for x in range(left,right+1):
            i=row*width+x
            assert map_cells[i]==(original[i]|0x400)
            allowed.add((x,row))
    assert width == old_layout["width"] and current_layout["height"] == old_layout["height"]
    assert current["warp_events"][:-1] == old["warp_events"]
    lodge = maps[LODGE]
    assert current["warp_events"][-1] == dict(x=11,y=19,elevation=0,dest_map=lodge["id"],dest_warp_id="2")
    assert [(e["x"],e["y"],e["dest_map"]) for e in lodge["warp_events"]] == [
        (x,11,maps[n]["id"]) for n,x in [(FOREST,3),(FOREST,4),(AZALEA,11),(AZALEA,12)]]
    for n,x,y in ((AZALEA,10,17),(FOREST,27,21)):
        tiles=layouts[maps[n]["layout"]]
        data=unpack((ROOT/tiles["blockdata_filepath"]).read_bytes())
        for j in range(4):
            for i in range(3):
                expected=0x3202 if j==3 else (0x3000 if j==2 and i==1 else 0x400)|(0x3df+3*j+i)
                assert data[(y+j)*tiles['width']+x+i]==expected,(n,x+i,y+j)
                if n==AZALEA:
                    allowed.add((x+i,y+j))
    assert current["object_events"] == old["object_events"]
    assert current["bg_events"][:-2] == old["bg_events"]
    assert current["connections"] == old["connections"]
    assert current_layout["primary_tileset"] == old_layout["primary_tileset"]
    assert current_layout["secondary_tileset"] == old_layout["secondary_tileset"]
    assert len(map_cells) == len(original)
    changes = {(i % width, i // width) for i, (a,b) in enumerate(zip(map_cells, original)) if a != b}
    assert changes and changes <= allowed, (changes-allowed)
    for name in ("AzaleaTown_Gym", "AzaleaTown_CharcoalKiln"):
        old_legacy = baseline_header(name)
        assert maps[name] == old_legacy
        layout = layouts[maps[name]["layout"]]
        assert layout == legacy_layouts[old_legacy["layout"]]
        border = layout["border_filepath"]
        assert (ROOT/border).read_bytes() == baseline_file(border)
        path = layout["blockdata_filepath"]
        previous = baseline_file(path)
        actual = (ROOT/path).read_bytes()
        if name == "AzaleaTown_Gym" and (ROOT/"crossroads/tools/johto_gym_training_rooms.py").is_file():
            from johto_gym_training_rooms import furnish, verify_training_floor
            assert actual == furnish(name, previous, layout["width"], layout["height"])
            verify_training_floor(name, previous, actual, maps[name])
        else:
            assert actual == previous
    return len(changes)


def verify_seam(maps, layouts, name, destination, expected):
    src, dst = maps[name], maps[destination]
    edge = next(c for c in src["connections"] if c["map"] == dst["id"])
    reverse = {"up":"down","down":"up","left":"right","right":"left"}
    assert dict(map=src["id"],direction=reverse[edge["direction"]],offset=-edge["offset"]) in dst["connections"]
    src_layout, dst_layout = layouts[src["layout"]], layouts[dst["layout"]]
    sw,sh=src_layout["width"],src_layout["height"]
    dw,dh=dst_layout["width"],dst_layout["height"]
    src_cells=unpack((ROOT/src_layout["blockdata_filepath"]).read_bytes())
    dst_cells=unpack((ROOT/dst_layout["blockdata_filepath"]).read_bytes())
    direction=edge["direction"]
    across=direction in ("left","right")
    matching=[]
    for line in range(sh if across else sw):
        value=line-edge["offset"]
        if not 0<=value<(dh if across else dw):
            continue
        if direction=="left":
            a,b=(0,line),(dw-1,value)
        elif direction=="right":
            a,b=(sw-1,line),(0,value)
        elif direction=="up":
            a,b=(line,0),(value,dh-1)
        else:
            a,b=(line,sh-1),(value,0)
        if (src_cells[a[1]*sw+a[0]]>>10,dst_cells[b[1]*dw+b[0]]>>10)==(12,12):
            matching.append(line)
    assert matching == list(expected), (name,destination,matching,expected)


def validate():
    maps = {n:read_header(n) for n in OWNED + ADJACENT + (LODGE,)}
    ids = {m["id"]:m for m in maps.values()}
    layouts = {l["id"]:l for l in json.loads((ROOT/"data/layouts/layouts.json").read_text())["layouts"]}
    previous_layouts = {l["id"]:l for l in json.loads(baseline_file("data/layouts/layouts.json"))["layouts"]}
    groups = json.loads((ROOT/"data/maps/map_groups.json").read_text())
    saved_groups = json.loads(baseline_file("data/maps/map_groups.json"))
    for key in ("gMapGroup_CrossroadsOlivine","gMapGroup_CrossroadsJohtoExpansion"):
        assert groups[key][:len(saved_groups[key])] == saved_groups[key]
    for n in (DAYCARE,GATE,PAVILION):
        assert groups["gMapGroup_CrossroadsJohtoExpansion"].count(n) == 1
    for n in EXISTING:
        m, old = maps[n], baseline_header(n)
        assert (m["id"],m["region_map_section"]) == (old["id"],old["region_map_section"])
        assert m["warp_events"][:len(old["warp_events"])] == old["warp_events"]
        assert (m["music"],m["weather"],m["coord_events"]) == (old["music"],old["weather"],old["coord_events"])
    for n in (AZALEA,PARK_ROAD,PARK):
        assert maps[n]["connections"] == baseline_header(n)["connections"]
    for n,other in ((FOREST,RANCH),(RANCH,FOREST)):
        assert maps[n]["connections"] == [c for c in baseline_header(n)["connections"] if c["map"] != maps[other]["id"]]
    count = verify_accepted_azalea(maps,layouts,previous_layouts)
    verify_seam(maps,layouts,FOREST,AZALEA,range(23,26))
    verify_seam(maps,layouts,AZALEA,"JohtoRoute33",range(21,24))
    verify_seam(maps,layouts,RANCH,"GoldenrodCity",range(13,16))
    verify_seam(maps,layouts,PARK_ROAD,"GoldenrodCity",range(13,16))
    verify_seam(maps,layouts,PARK_ROAD,PARK,range(13,16))
    assert [n["dest_map"] for n in maps[GATE]["warp_events"]] == [maps[FOREST]["id"]]*2 + [maps[RANCH]["id"]]*2
    assert maps[DAYCARE]["object_events"][0]["script"] == "Route117_PokemonDayCare_EventScript_DaycareWoman"
    assert any(a["script"] == "Route117_EventScript_DaycareMan" for a in maps[RANCH]["object_events"])
    assert maps[RESIDENCE]["object_events"] == baseline_header(RESIDENCE)["object_events"]
    assert maps[WORKSHOP]["object_events"] == baseline_header(WORKSHOP)["object_events"]

    attrs = {k:unpack((ROOT/"data/tilesets"/bank/local/"metatile_attributes.bin").read_bytes())
             for k,(bank,local) in TILE_BANKS.items()}
    total_dry = 0
    for n in OWNED+(LODGE,):
        m = maps[n]
        layout = layouts[m["layout"]]
        w,h = layout["width"],layout["height"]
        assert (w+14)*(h+14) <= 10240
        cells = unpack((ROOT/layout["blockdata_filepath"]).read_bytes())
        dry = {(i%w,i//w) for i,c in enumerate(cells) if c>>12 in (0,3) and not c&0xC00}
        wet = {(i%w,i//w) for i,c in enumerate(cells) if c>>12==1 and not c&0xC00}
        objects = {(o["x"],o["y"]) for o in m["object_events"]}
        entries = {(e["x"],e["y"]) for e in m["warp_events"]}
        assert objects <= dry and not objects & entries, (n,objects-dry,objects&entries)
        bank = [attrs[layout[k]] for k in ("primary_tileset","secondary_tileset")]
        def behavior(tile):
            number=tile&1023
            return bank[number//512][number%512]&255
        for e in m["warp_events"]:
            assert ids[e["dest_map"]]["warp_events"][int(e["dest_warp_id"])]["dest_map"]==m["id"]
            tile = cells[e["y"]*w+e["x"]]
            assert behavior(tile) in (0x60,0x61,0x62,0x63,0x64,0x65,0x69), (n,e,hex(tile),hex(behavior(tile)))
        assert all((i%w,i//w) in entries for i,c in enumerate(cells)
                   if c>>12 in (0,3) and not c&0xC00 and behavior(c) in (0x62,0x63,0x64,0x65)), n
        public = dry-objects-entries
        reach = visit(public,min(public))
        assert reach == public,(n,'Disconnected floor',sorted(public-reach))
        for e in m["warp_events"]+m["object_events"]+m["bg_events"]:
            assert any(p in reach for p in near((e["x"],e["y"]))),(n,'No public approach',e)
        if n in SWIM_MAPS:
            assert wet and all(behavior(cells[y*w+x]) in range(0x10,0x16) for x,y in wet)
            # Each public pool has a shore reachable from the rest of the floor.
            pending = set(wet)
            while pending:
                body = visit(pending,min(pending))
                assert any(p in reach for point in body for p in near(point)),(n,'No Surf landing')
                pending -= body
        total_dry += len(reach)
    print(f"Original southeast district: {len(OWNED)+1} maps, {total_dry} connected public floors, {count} Azalea terrain edits outside the original facades, and reachable doors, signs and services.")
    return set(OWNED)


if __name__ == "__main__":
    validate()
