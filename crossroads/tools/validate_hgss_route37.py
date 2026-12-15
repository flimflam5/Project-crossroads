"""Check actual Route 37 terrain classes, both streamed borders and old Continue landings."""
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import struct

from johto_movement import next_position

ROOT = Path(__file__).resolve().parents[2]


def document(path):
    return json.loads((ROOT / path).read_text())


def words(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data)//2}H", data)


def validate():
    maps = {name: document(f"data/maps/{name}/map.json") for name in ("JohtoRoute37","JohtoRoute36","EcruteakCity")}
    route = maps["JohtoRoute37"]
    layouts = {item["id"]:item for item in document("data/layouts/layouts.json")["layouts"]}
    layout = layouts[route["layout"]]
    assert (layout["width"],layout["height"]) == (39,39)
    old_layout = layouts["LAYOUT_JOHTO_ROUTE37"]
    assert (old_layout["width"], old_layout["height"]) == (28,40)
    assert old_layout["blockdata_filepath"] != layout["blockdata_filepath"]
    legacy = (ROOT / old_layout["blockdata_filepath"]).read_bytes()
    assert sha256(legacy).hexdigest() == "c065a5a0759f90d0e37c7e9c50d0c0638526dc6fa565519003efd984e8f8592e"
    old = struct.unpack("<1120H", legacy)
    cells = words(layout["blockdata_filepath"])
    assert len(cells)==1521 and words(layout["border_filepath"]) == (0x04c6,)*4
    for y in range(7):
        assert cells[y*39:y*39+28] == old[y*28:y*28+28]
    assert {(e["x"],e["y"],e["script"]) for e in route["bg_events"]} == {
        (11,13,"Route37_SignNorth"), (23,37,"Route37_SignDig")
    }
    resident, red, blue, black = route["object_events"]
    accepted = document("crossroads/hgss/contracts/JohtoRoute37-metadata-0.9.1.json")
    assert resident == accepted["object_events"][0] and not route["warp_events"]
    assert [(e["x"],e["y"]) for e in (red,blue,black)] == [(24,17),(29,17),(27,19)]
    assert [e["graphics_id"] for e in (red,blue,black)] == [
        "OBJ_EVENT_GFX_ROUTE37_APRICORN_RED", "OBJ_EVENT_GFX_ROUTE37_APRICORN_BLUE",
        "OBJ_EVENT_GFX_ROUTE33_APRICORN_BLACK",
    ]
    from PIL import Image
    graphic = "graphics/object_events/pics/misc/"
    plain = Image.open(ROOT / (graphic + "apricorn_tree.png"))
    palette = [tuple(map(int, row.split())) for row in
               (ROOT / "graphics/object_events/palettes/route37_apricorns.pal").read_text().splitlines()[3:]]
    assert len(palette) == 16
    for i in set(plain.tobytes()):
        assert palette[i] == tuple(plain.getpalette()[i*3:i*3+3]), ("tree foliage", i)
    for fruit,kind in (("pink","red"),("black","blue")):
        mask = Image.open(ROOT / (graphic + "route33_apricorn_" + fruit + ".png"))
        colors = {palette[index] for index, base in zip(mask.tobytes(), plain.tobytes()) if index != base}
        assert len(colors) == 3 and all((r > g and r > b if kind == "red" else b > r and b > g)
                                        for r,g,b in colors), (kind, colors)
    src = document("crossroads/hgss/canonical_events/johto-outdoor-geometry.json")["areas"]["MAP_ROUTE_37"]
    assert src["origin"] == [384,192] and src["dimensions"] == [32,32]
    attrs = (words("data/tilesets/primary/hgss_ecruteak_buffer/metatile_attributes.bin")
             + words("data/tilesets/secondary/hns_routes30_31/metatile_attributes.bin"))
    def behavior(x,y):
        return attrs[cells[y*39+x]&1023]&255 if 0<=x<39 and 0<=y<39 else None
    for i,perm in enumerate(src["cells"][0]["permissions"]):
        x,y = i%32+7,i//32+7
        v = cells[y*39+x]
        if (x,y) == (17,38):
            assert perm&0x8000 and v == 0x3121, "Former sign cell is now a continuous road"
            continue
        if (x,y) == (23,37):
            assert perm&0x8000 and v == 0x0403, "Dig sign now uses the blocked shoulder"
            continue
        assert bool(v&0xc00)==bool(perm&0x8000),(x,y,perm,v)
        if perm == 0x803b:
            assert behavior(x,y)==0x3b,(x,y,"south ledge",v)
        elif perm == 2:
            assert v>>12==3 and behavior(x,y)==2,(x,y,"encounter grass",v)
        elif not (perm&0x8000):
            assert v>>12==3 and behavior(x,y) in (0,7),(x,y,"dry floor",v)
    occupied = {(e["x"],e["y"]) for e in route["object_events"]}
    dry = {(i%39,i//39) for i,value in enumerate(cells) if not value&0xc00} - occupied
    edges = {}
    reverse = {point:[] for point in dry}
    for x,y in dry:
        around = {next_position(x,y,dx,dy,behavior) for dx,dy in ((0,1),(0,-1),(1,0),(-1,0))}
        edges[x,y] = around & dry
        for dest in edges[x,y]:
            reverse[dest].append((x,y))
    for graph in (edges,reverse):
        queue=deque([(14,0)])
        seen=set(queue)
        while queue:
            for point in graph[queue.popleft()]:
                if point not in seen:
                    seen.add(point)
                    queue.append(point)
        assert seen==dry,("private one-way pocket",dry-seen)
    assert all(any((x+dx,y+dy) in dry for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)))
               for x,y in occupied | {(w["x"],w["y"]) for w in route["bg_events"]})
    from validate_ecruteak_family import signature
    for dest,rows,neighbor_rows,expected in (
        ("EcruteakCity",range(7),range(57,64),25),
        ("JohtoRoute36",range(32,39),range(7),14 if maps["JohtoRoute36"]["layout"]=="LAYOUT_JOHTO_ROUTE36" else 25),
    ):
        peer=maps[dest]
        link=next(e for e in route["connections"] if e["map"]==peer["id"])
        assert link["offset"]==-expected and any(c["map"]==route["id"] and c["offset"]==expected for c in peer["connections"])
        across=layouts[peer["layout"]]
        other=words(across["blockdata_filepath"])
        x_offset=-link["offset"]
        originals={v&1023 for y in rows for v in cells[y*39:y*39+39]}
        for y in neighbor_rows:
            originals.update(other[y*across['width']+x+x_offset]&1023 for x in range(39) if x+x_offset<across['width'])
        if dest=="EcruteakCity":
            other_sets=("bl_gym_ecruteak","bl_gym_ecruteak")
        elif across["id"]=="LAYOUT_JOHTO_ROUTE36":
            other_sets=("general","western_city")
        else:
            other_sets=("general","hns_routes30_31")
        for metatile in originals:
            assert signature(*other_sets,metatile,False)==signature("hgss_ecruteak_buffer","hns_routes30_31",metatile,False),(dest,"scrolling seam",hex(metatile))
        far_y,our_y=(across['height']-1,0) if dest=="EcruteakCity" else (0,38)
        paired = {x for x in range(39) if (x,our_y) in dry and x+x_offset<across["width"]
                  and not other[far_y*across["width"]+x+x_offset]&0xc00}
        assert paired, ("sealed connection",dest)
        if dest == "JohtoRoute36" and across["id"] == "LAYOUT_HGSS_ROUTE36":
            assert paired == set(range(11,23)), ("partially blocked south road", paired)
    legacy_dry={(i%28,i//28) for i,v in enumerate(old) if not v&0xc00}
    print(f"Route 37: 1,024 HGSS permissions, two pixel/behavior-matched seams, {len(dry)} mutually reachable landings. Of {len(legacy_dry)} former clear coordinates, {len(legacy_dry-dry)} need Continue recovery. Static checks.")
    return {"JohtoRoute37"}


if __name__ == "__main__":
    validate()
