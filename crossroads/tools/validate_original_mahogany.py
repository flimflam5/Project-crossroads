"""Verify authored regional geometry, route seams and append-only stable metadata."""
import copy
import json

from build_johto_mahogany import (
    MORTAR, OWNED, LAKE, LAKE_LAYOUT, MART, CENTER, NEW, RANGER, YARD, RESIDENCE, WORKSHOP,
    DISUSED_FLOOR_IDS, FLOOR, CAVERN_VOID,
    ROAD, ROOT, TOWN, TOWN_LAYOUT, fields, install, read_words, source, warp, sign, PINE, RIDGE,
)
from build_johto_underworks import (
    BALANCE, ICE, GATE, BRIDGE, FISH, GYM, HIDEOUT, OWNED as EXT, NEW as NEW_EXT, install as extend,
)
from johto_original_maps import new_header
from build_johto_mountains import floor as mountain_floor


def read(path: str):
    return json.loads((ROOT / path).read_text())


def active():
    return all((ROOT / f"data/maps/{name}/map.json").exists() for name, _ in NEW)


def remove_supply(m):
    """Undo only the exact new door and sign for the older Gym comparison."""
    m=copy.deepcopy(m)
    assert m["warp_events"][-2:] == [warp(29+i,10,"MAP_JOHTO_ROUTE43_MAHOGANY_GATE",i) for i in (0,1)]
    assert m["bg_events"].pop() == sign(28,11,"BlUnder_TownPost")
    del m["warp_events"][-2:]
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


def check_foothills(cells, width):
    """Keep the gate on the west seam, with dry paths and unbroken cliff faces inland."""
    from hgss_ecruteak_family import FOOTHILL_FACE, FOOTHILL_TRAIL, GATE_PRIMARY
    from validate_ecruteak_family import signature

    gate = {(i % width, i // width) for i, cell in enumerate(cells)
            if GATE_PRIMARY <= cell & 0x3FF < GATE_PRIMARY + 49}
    assert gate == {(x, y) for x in range(3) for y in range(12, 19)}, "Gate graphics on Route 42 terrain"
    assert cells.count(0x3000 | FOOTHILL_TRAIL) == 76, "Missing dry foothill trail"
    for left, length in ((8, 10), (20, 9), (33, 9), (45, 10)):
        start = 3 * width + left
        row = [0x0478] + [0x0400 | FOOTHILL_FACE] * (length - 2) + [0x047D]
        assert list(cells[start:start + length]) == row, ("Broken cliff face", left)

    # Check actual decoded pixels as well as the IDs. Gate packing can replace
    # individual 8x8 graphics even on metatiles outside the gate's own range.
    for tile, original, attribute in ((FOOTHILL_TRAIL, 0x129, 0x1000),
                                      (FOOTHILL_FACE, 0x7C, 0x1000),
                                      (0x78, 0x78, 0x1000), (0x7D, 0x7D, 0)):
        _, pixels = signature("general", "western_city", original, False)
        decoded = signature("hgss_ecruteak_gate_buffer", "western_city", tile, False)
        assert decoded == (attribute, pixels), ("Route 42 terrain pixels or layer", hex(tile))


def district(maps,sizes,tiles):
    # A clipped trunk can leave an invisible wall without blocking any route.
    # Infer the intended origin from each surviving piece in both directions.
    parts={v:(dx,dy) for dy,row in enumerate(PINE) for dx,v in enumerate(row)}
    for n in (TOWN,ROAD,RIDGE,LAKE):
        w,h=sizes[n]
        cells=tiles[n]
        for i,v in enumerate(cells):
            if v in parts:
                dx,dy=parts[v]
                x,y=i%w-dx,i//w-dy
                assert 0<=x<w-1 and 0<=y<h-2
                assert all(cells[(y+b)*w+x+a]==k for k,(a,b) in parts.items()),(n,"Clipped tree",x,y)
        assert 0x04D3 not in cells,(n,"Invisible grass blocker")
    check_foothills(tiles[ROAD], sizes[ROAD][0])
    old=read_words(source("data/layouts/MahoganyTown/map.bin"))
    for left,y in ((33,29),(20,7),(7,7),(34,7)):
        for x in range(left,left+4):
            i=y*48+x
            assert tiles[TOWN][i]==(old[i]&0x3ff)|0x400,("Roof collision",x,y)
    assert not {0x3209,0x072E,0x0736,0x073E}.intersection(tiles[TOWN]),"Exterior stairs"
    # Route 44 scrolls into a different secondary bank. Its track and the
    # town paving formerly shared the ID 0x202 but not the constituent tiles.
    east=read_words((ROOT/"data/layouts/JohtoRoute44/map.bin").read_bytes())
    assert all((east[y*48+x]&0x3ff)<512 for y in range(28) for x in range(8))
    assert all(east[y*48+x]==tiles[TOWN][(y+8)*48+40+x]==0x3129
               for y in range(13,16) for x in range(8)), "East road bank mismatch"
    assert {(x,y) for y in range(8,36) for x in range(41,48)
            if (tiles[TOWN][y*48+x]&0x3ff)>=512}=={(41,26),(41,27),(41,28)}
    for n in EXT:
        hdr=maps[n]
        w,_=sizes[n]
        cells=tiles[n]
        entries=hdr["warp_events"]
        start=(6,9) if n in (GATE,BRIDGE,FISH) else (3,4)
        floor,public=dry_component(hdr,w,cells,[start])
        assert floor==public,(n,floor-public)
        if n in (BALANCE,ICE):
            assert cells.count(mountain_floor("ice")) >= 30
            public=reachable({(x,y) for x,y in public if cells[y*w+x]!=mountain_floor("ice")},start)
        for e in entries+hdr["object_events"]+hdr["bg_events"]:
            assert public.intersection(neighbors(e["x"],e["y"])),(n,e,"No dry approach")
            solid=cells[e["y"]*w+e["x"]]&0xC00
            assert bool(solid)==(e in hdr["bg_events"]),(n,e,"Fixture collision")
        for i,e in enumerate(entries):
            back=next(h for h in maps.values() if h["id"]==e["dest_map"])
            door=back["warp_events"][int(e["dest_warp_id"])]
            assert (door["dest_map"],door["dest_warp_id"])==(hdr["id"],str(i))
    for outdoor,first,x,y,indoor,leaf in (
            (TOWN,7,29,10,GATE,0),(RIDGE,0,19,30,GATE,2),
            (RIDGE,2,20,24,BRIDGE,0),(RIDGE,4,20,11,BRIDGE,2)):
        w,_=sizes[outdoor]
        for i in (0,1):
            assert maps[outdoor]["warp_events"][first+i]==warp(x+i,y,maps[indoor]["id"],leaf+i)
            assert tiles[outdoor][y*w+x+i]==0x33E6
            assert tiles[outdoor][(y+1)*w+x+i]>>10==12
            row=2 if leaf else 11
            assert maps[indoor]["warp_events"][leaf+i]==warp(6+i,row,maps[outdoor]["id"],first+i)
            assert tiles[indoor][row*14+6+i]==(0x320B if leaf else 0x3208+i)
    assert maps[LAKE]["warp_events"][1]==warp(10,6,maps[FISH]["id"],0)
    assert maps[YARD]["warp_events"][1]==warp(2,8,maps[HIDEOUT[0]]["id"],0)
    assert maps[GYM]["warp_events"][2]==warp(9,3,maps[BALANCE]["id"],0)


def validate():
    if not active():
        return set()
    layouts=read("data/layouts/layouts.json")["layouts"]
    by_layout={l["id"]:l for l in layouts}
    maps={n:read(f"data/maps/{n}/map.json") for n in (*OWNED,*EXT,GYM)}
    ids={m["id"]:n for n,m in maps.items()}
    checks=copy.deepcopy(maps)
    checks[GYM]["warp_events"]=checks[GYM]["warp_events"][:2]
    for n,parent in NEW_EXT:
        checks[n]=new_header(n,maps[parent]["region_map_section"],"MUS_LILYCOVE")
    expected_tiles={}
    sizes={}
    outputs={}
    for build in (install,extend):
        build(checks,sizes,expected_tiles,layouts,by_layout,lambda p,b:outputs.update({p:b}),lambda *a:None)
    from build_eight_gym_integration import protect_gym_body
    protect_gym_body(TOWN,expected_tiles[TOWN],sizes[TOWN][0])
    district(checks,sizes,expected_tiles)
    from build_johto_transport import apply_header
    for n in checks:
        apply_header(checks[n])
    for n,h in maps.items():
        assert h==checks[n],(n,"map output drift")
        if n==GYM: # Floor is independently checked by validate_eight_gyms.
            continue
        reference=by_layout[h["layout"]]
        assert read_words((ROOT/reference["blockdata_filepath"]).read_bytes())==tuple(expected_tiles[n]),(n,"geometry output drift")
        for i,e in enumerate(h["warp_events"]):
            if e["dest_map"] in ids:
                back=maps[ids[e["dest_map"]]]["warp_events"][int(e["dest_warp_id"])]
                assert back["dest_map"]==h["id"],(n,i,e,back)
        if n in OWNED and n not in (RANGER,YARD):
            old=fields(n)
            assert h["id"]==old["id"] and h["connections"]==old["connections"]
            assert h["warp_events"][:len(old["warp_events"])]==old["warp_events"]
            current_actors=[e for e in h["object_events"] if e.get("script")!="LedgerRail_Clerk"]
            assert [(e["x"],e["y"]) for e in current_actors]==[(e["x"],e["y"]) for e in old["object_events"]]
            if n==CENTER:
                rail=[e for e in h["object_events"] if e.get("script")=="LedgerRail_Clerk"]
                assert len(rail)==1 and (rail[0]["x"],rail[0]["y"])==(12,4)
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
        assert not ids_on_floor.intersection((*DISUSED_FLOOR_IDS,0x3B4,0x24C,0x254)), (name,"Incorrect floor graphics")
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
    protected={(x,31) for x in range(8,14)} | {(x,32) for x in range(7,15)}
    for y in range(26,37):
        for x in range(6,16):
            i=y*48+x
            if (x,y) in protected:
                assert expected_tiles[TOWN][i]&0xC00,("Gym roof collision",x,y)
                assert expected_tiles[TOWN][i]&0x3FF==old_town[i]&0x3FF
            else:
                assert expected_tiles[TOWN][i]==old_town[i],("Gym boundary changed",x,y)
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
            if key=="layout":
                continue
            if n==CENTER and key=="object_events":
                rail=[e for e in m[key] if e.get("script")=="LedgerRail_Clerk"]
                assert len(rail)==1 and (rail[0]["x"],rail[0]["y"])==(12,4)
                assert [e for e in m[key] if e.get("script")!="LedgerRail_Clerk"]==fields(n)[key]
                continue
            assert m[key]==fields(n)[key],(n,key)
    return set(OWNED+EXT)


if __name__=="__main__":
    done=validate()
    assert done
    print("Original Mahogany basin layout, all cave/room exits, shoreline, historical map IDs and Gym boundaries passed",len(done))
