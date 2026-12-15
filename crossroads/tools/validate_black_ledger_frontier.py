#!/usr/bin/env python3
"""Check the new Frontier public grounds, visitor services and dry returns."""

from pathlib import Path
import json

from validate_black_ledger_coast import adjacent, flood, tile_attributes, words

ROOT=Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT/path).read_text())


def behavior(attr, word):
    n=word&1023
    return attr[n>=512][n%512]&255


def validate():
    names=("JohtoRoute40","FrontierPromenade","FrontierVisitorGallery")
    maps=[load(f"data/maps/{n}/map.json") for n in names]
    layouts={l["id"]:l for l in load("data/layouts/layouts.json")["layouts"]}
    attrs=tile_attributes()
    items=[]
    for m in maps:
        descriptor=layouts[m["layout"]]
        w,h=descriptor["width"],descriptor["height"]
        data=words(descriptor["blockdata_filepath"])
        objects={(e["x"],e["y"])for e in m["object_events"]}
        dry={(i%w,i//w) for i,v in enumerate(data) if v&0xfc00==0x3000}-objects
        available=tuple(attrs[descriptor[k]] for k in ("primary_tileset","secondary_tileset"))
        items.append((w,h,data,dry,available))
    route, promenade, room=maps
    r,g,h=items
    assert dict(direction="up",map=promenade["id"],offset=0) in route["connections"]
    assert promenade["connections"]==[dict(direction="down",map=route["id"],offset=0)]
    for x in (18,19,20):
        assert (x,0) in flood((14,27),r[3])
        assert (x,23) in flood((17,10),g[3])
        assert r[2][x]==g[2][23*g[0]+x]==0x3336
    assert promenade["warp_events"]==[
        dict(x=17,y=9,elevation=0,dest_map=room["id"],dest_warp_id="0"),
        dict(x=10,y=9,elevation=0,dest_map="MAP_FRONTIER_PIER_GATE",dest_warp_id="0"),
    ]
    assert behavior(g[4],g[2][9*g[0]+10]) == 0x60
    assert (10,10) in flood((17,10),g[3])
    assert room["warp_events"]==[dict(x=9,y=13,elevation=0,dest_map=promenade["id"],dest_warp_id="0")]
    assert behavior(g[4],g[2][9*g[0]+17])==0x60 and behavior(h[4],h[2][13*h[0]+9])==0x65
    for m, item, start in ((promenade,g,(17,10)),(room,h,(9,13))):
        public=flood(start,item[3]|{start})
        assert public>=item[3],(m["name"],"Disconnected dry area")
        for event in m["object_events"]+m["bg_events"]:
            point=event["x"],event["y"]
            assert any(pos in public for pos in adjacent(*point)), (m["name"],point)
    assert behavior(h[4],h[2][6*h[0]+14])==0x80
    assert sum(e["script"]=="Johto_AtlasBoard" for e in room["bg_events"])==1
    assert {e["script"] for e in room["object_events"]}=={"FrontierVisitorDesk","FrontierVisitorNotes"}
    print("Frontier grounds, three reciprocal walking lanes, visitor exhibits, counter and dry public return PASS")
    from validate_frontier_courts import verify_courts
    from validate_western_furniture import verify as verify_furniture
    verify_furniture()
    return set(names[1:]) | verify_courts()


if __name__=="__main__":
    validate()
