"""Check Route 31's accepted map identities, entrance graph, GBA terrain and art."""
import json
from collections import deque
from pathlib import Path

from build_hgss_route31 import WIDTH, HEIGHT, GATE, CAVE, permissions, terrain
from build_hgss_route31_assets import OUT, ROOT, project_cell, shorts


def read_json(path):
    return json.loads((ROOT/path).read_text())


def validate():
    name="JohtoRoute31"
    route=read_json(f"data/maps/{name}/map.json")
    layouts=read_json("data/layouts/layouts.json")["layouts"]
    layout=next(l for l in layouts if l["id"]==route["layout"])
    assert route["layout"]=="LAYOUT_JOHTO_ROUTE31"
    assert (layout["width"],layout["height"])==(64,32)
    assert layout["secondary_tileset"]=="gTileset_HnsRoutes30And31"
    cells=shorts(ROOT/layout["blockdata_filepath"])
    assert list(cells)==terrain()
    # Preserve both old destination indices. The second physical gate row
    # shares HGSS's single corresponding inside portal.
    doors=route["warp_events"]
    assert [(p["x"],p["y"],p["dest_map"],int(p["dest_warp_id"])) for p in doors]==[
        (53,13,CAVE,1),(6,14,GATE,1),(6,13,GATE,1)]
    for other,index,want in (("DarkCave_1F",1,"0"),("VioletCity_EastGate",1,"1")):
        exit_=read_json(f"data/maps/{other}/map.json")["warp_events"][index]
        assert (exit_["dest_map"],exit_["dest_warp_id"])==(route["id"],want)
    assert [(e["x"],e["y"],e["script"]) for e in route["coord_events"]]==[
        (6,14,"HgssViolet_EastRouteEnter"),(6,13,"HgssViolet_EastRouteEnter")]
    assert route["connections"]==[dict(map="MAP_JOHTO_ROUTE30",direction="down",offset=32)]
    south=read_json("data/maps/JohtoRoute30/map.json")
    assert dict(map=route["id"],direction="up",offset=-32) in south["connections"]
    dry={(i%WIDTH,i//WIDTH) for i,v in enumerate(cells) if v>>12==3 and not v&0xc00}
    water={(i%WIDTH,i//WIDTH) for i,v in enumerate(cells) if v>>12==1 and not v&0xc00}
    assert water=={(i%WIDTH,i//WIDTH) for i,p in enumerate(permissions()) if p==16}
    assert len(water)==78
    # Test connectivity with Joe's stationary resident, signs and the
    # Apricorn tree occupied; avoid passing *through* the active thresholds.
    anchors={(p["x"],p["y"]) for p in doors}
    floor=dry-anchors-{(o["x"],o["y"]) for o in route["object_events"]}
    queue=deque([(7,14)]);seen=set(queue)
    while queue:
        x,y=queue.popleft()
        for point in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if point in floor and point not in seen:seen.add(point);queue.append(point)
    assert seen==floor and {(7,13),(53,14),(38,31),(39,31),(40,31)}<=seen
    for p in range(len(cells)):
        if permissions()[p]&0x8000:
            assert cells[p]&0xc00,(p%WIDTH,p//WIDTH,"source obstacle made traversable")
    assert (23,17) in dry and route["object_events"][0]["x"]==23 and route["object_events"][0]["y"]==17
    tree_locations={(row["x"],row["y"],row["graphics_id"],row["script"]) for row in route["object_events"][4:]}
    assert tree_locations=={(26,15,"OBJ_EVENT_GFX_ROUTE33_APRICORN_BLACK","HgssRoute31_BlackApricorn"),
                            (40,21,"OBJ_EVENT_GFX_CUTTABLE_TREE","EventScript_CutTree"),
                            (21,12,"OBJ_EVENT_GFX_CUTTABLE_TREE","EventScript_CutTree")}
    assert {(o["x"],o["y"]) for o in route["object_events"]}<=dry
    attrs=shorts(ROOT/OUT/"metatile_attributes.bin")
    assert attrs[project_cell(169)-512]&255==0x60
    assert attrs[project_cell(316)-512]&255==0x63
    print(f"PASS Route31 source permissions, {len(floor)} contiguous dry cells, {len(water)} Surf cells, paired gate and cave returns")

if __name__=="__main__":
    validate()
