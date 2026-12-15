"""Verify authored regional geometry, route seams and append-only stable metadata."""
import copy
import json

from build_johto_mahogany import (
    MORTAR, OWNED, LAKE, LAKE_LAYOUT, MART, CENTER, NEW, RANGER, YARD, RESIDENCE, WORKSHOP,
    DISUSED_FLOOR_IDS, FLOOR, CAVERN_VOID,
    ROAD, ROOT, TOWN, TOWN_LAYOUT, fields, install, read_words, source, warp, sign,
)


def read(path: str):
    return json.loads((ROOT / path).read_text())


def active():
    return all((ROOT / f"data/maps/{name}/map.json").exists() for name, _ in NEW)


def remove_supply(m):
    """Undo only the exact new door and sign for the older Gym comparison."""
    m=copy.deepcopy(m)
    expected_door = warp(40,28,"MAP_MAHOGANY_TOWN_SUPPLY_OFFICE",0)
    expected_sign = sign(38,29,"BlSupplyOffice_Sign")
    assert m["warp_events"][-1]==expected_door and m["bg_events"][-1]==expected_sign
    assert m["layout"]==TOWN_LAYOUT
    m["layout"]=fields(TOWN)["layout"]
    del m["warp_events"][-1:]
    del m["bg_events"][-1:]
    return m


def neighbors(x,y):
    return ((x-1,y),(x+1,y),(x,y-1),(x,y+1))


def reachable(points,start):
    seen={start}
    pending=[start]
    while pending:
        for point in neighbors(*pending.pop()):
            if point in points and point not in seen:
                seen.add(point)
                pending.append(point)
    return seen


def dry_component(header, w, data, starts):
    actors={(e["x"],e["y"]) for e in header["object_events"]}
    warps={(e["x"],e["y"]) for e in header["warp_events"]}
    dry={(i%w,i//w) for i,v in enumerate(data) if v>>12==3 and not v&0xc00}
    floor=dry-actors-warps
    assert set(starts)<=floor,(header["name"],starts)
    public=set().union(*(reachable(floor,s) for s in starts))
    return floor,public


def validate():
    if not active():
        return set()
    layouts=read("data/layouts/layouts.json")["layouts"]
    by_layout={l["id"]:l for l in layouts}
    maps={n:read(f"data/maps/{n}/map.json") for n in OWNED}
    ids={m["id"]:n for n,m in maps.items()}
    checks=copy.deepcopy(maps)
    expected_tiles={}
    sizes={}
    outputs={}
    install(checks,sizes,expected_tiles,layouts,by_layout,lambda p,b:outputs.update({p:b}),lambda *a:None)
    for n,h in maps.items():
        assert h==checks[n],(n,"map output drift")
        reference=by_layout[h["layout"]]
        assert read_words((ROOT/reference["blockdata_filepath"]).read_bytes())==tuple(expected_tiles[n]),(n,"geometry output drift")
        for i,e in enumerate(h["warp_events"]):
            if e["dest_map"] in ids:
                back=maps[ids[e["dest_map"]]]["warp_events"][int(e["dest_warp_id"])]
                assert back["dest_map"]==h["id"],(n,i,e,back)
        if n not in (RANGER,YARD):
            old=fields(n)
            assert h["id"]==old["id"] and h["connections"]==old["connections"]
            assert h["warp_events"][:len(old["warp_events"])]==old["warp_events"]
            assert [(e["x"],e["y"]) for e in h["object_events"]]==[(e["x"],e["y"]) for e in old["object_events"]]
    for path,b in outputs.items():
        assert (ROOT/path).read_bytes()==b,(path,"registration/migration output drift")
    for n,parent,index,point,approach in ((RANGER,LAKE,0,(39,35),(39,36)),(YARD,TOWN,6,(40,28),(40,29))):
        outer=maps[parent]["warp_events"][index]
        inner=maps[n]["warp_events"][0]
        assert (outer["x"],outer["y"])==point
        assert outer["dest_map"]==maps[n]["id"] and int(outer["dest_warp_id"])==0
        assert inner==warp(6,10,maps[parent]["id"],index)
        w,_=sizes[parent]
        cells=expected_tiles[parent]
        assert cells[approach[1]*w+approach[0]]>>10==12
        assert expected_tiles[n][10*13+6]==0x3209
        floor,public=dry_component(maps[n],13,expected_tiles[n],[(6,9)])
        assert floor==public
        for e in maps[n]["object_events"]+maps[n]["bg_events"]:
            assert public.intersection(neighbors(e["x"],e["y"])),(n,e)
    for name in (RANGER,YARD,RESIDENCE,WORKSHOP):
        ids_on_floor = {cell & 0x3FF for cell in expected_tiles[name]}
        assert (FLOOR & 0x3FF) in ids_on_floor, (name,"Missing visible floor")
        assert not ids_on_floor.intersection((*DISUSED_FLOOR_IDS,0x3B4)), (name,"Incorrect floor graphics")
    for n in MORTAR:
        hdr=maps[n]
        layout=by_layout[hdr["layout"]]
        assert layout["secondary_tileset"]=="gTileset_Cave"
        assert CAVERN_VOID in expected_tiles[n] and 0x0400 not in expected_tiles[n]
        assert read_words(outputs[layout["border_filepath"]])==(CAVERN_VOID,)*4
        w,_=sizes[n]
        floor,public=dry_component(hdr,w,expected_tiles[n],[(3,5)])
        assert floor==public
        for e in hdr["warp_events"]+hdr["object_events"]+hdr["bg_events"]:
            assert public.intersection(neighbors(e["x"],e["y"])),(n,e)
        assert sum(v>>12==1 for v in expected_tiles[n])>=10
    old_road=read_words(source("data/layouts/JohtoRoute42/map.bin"))
    old_town=read_words(source("data/layouts/MahoganyTown/map.bin"))
    assert all(expected_tiles[ROAD][y*64+x]==old_road[y*64+x] for y in range(28)
               for x in (*range(7),*range(57,64)))
    assert all(expected_tiles[TOWN][y*48+x]==old_town[y*48+x] for y in range(26,37) for x in range(6,16))
    assert remove_supply(maps[TOWN])==fields(TOWN)
    w,_=sizes[LAKE]
    lake_map=expected_tiles[LAKE]
    wet={(i%w,i//w) for i,v in enumerate(lake_map) if v==0x1170}
    assert len(wet)>600 and reachable(wet,next(iter(wet)))==wet
    floor,public=dry_component(maps[LAKE],w,lake_map,[(24,42)])
    island=floor-public
    assert len(island)>20 and reachable(island,next(iter(island)))==island
    assert any(wet.intersection(neighbors(*point)) for point in island)
    mask=outputs["data/layouts/BlackLedgerLakeOfRage/continue.bin"]
    assert maps[LAKE]["layout"]==LAKE_LAYOUT
    assert all(mask[y*w+x]==1 for x,y in island)
    assert all(mask[y*w+x]==2 for x,y in wet)
    assert all(mask[y*w+x]==5 for x,y in public)
    for n in (CENTER,MART):
        m=maps[n]
        assert m["layout"]!=fields(n)["layout"]
        for key in m:
            if key!="layout":
                assert m[key]==fields(n)[key],(n,key)
    return set(OWNED)


if __name__=="__main__":
    done=validate()
    assert done
    print("Original Mahogany basin layout, all cave/room exits, shoreline, historical map IDs and Gym boundaries passed",len(done))
