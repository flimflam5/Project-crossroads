#!/usr/bin/env python3
"""Controller-only Black Ledger highland journeys from copied real batteries."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

from build_johto_mahogany import MORTAR, LAKE, ROAD, RIDGE, CENTER, MART, RESIDENCE, RANGER, TOWN, YARD


# Generate fixtures on the previous release with the same menu input as an
# actual player. Each coordinate is covered or a new warp on this release.
LEGACY = {
    "home-roof": (TOWN,(9,7)),
    "mart-roof": (TOWN,(22,7)),
    "workshop-roof": (TOWN,(36,7)),
    "center-roof": (TOWN,(35,29)),
    "gym-roof": (TOWN,(10,31)),
    "future-gate": (TOWN,(29,9)),
    "future-ridge": (RIDGE,(20,23)),
    "future-gate-threshold": (RIDGE,(20,30)),
    "future-cottage": (LAKE,(11,5)),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--save",type=Path,required=True)
    parser.add_argument("--rom-sha256",required=True)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument("--migration",choices=("walk","surf","island"))
    modes.add_argument("--district",action="store_true",help="Test the new lake, ridge and Mahogany rooms")
    modes.add_argument("--capture-legacy",action="store_true",help="Create fixtures from the previous release")
    modes.add_argument("--legacy",choices=tuple(LEGACY),help="Continue a matching --capture-legacy fixture")
    args=parser.parse_args()
    root=args.root.resolve()
    out=args.output.resolve()
    rom=root/"pokeemerald.gba"
    assert digest(rom)==args.rom_sha256
    input_hash=digest(args.save)
    out.mkdir(parents=True,exist_ok=False)
    private=out/"private"
    private.mkdir()
    battery=private/"input-copy.sav"
    shutil.copyfile(args.save,battery)
    wrapper=root/"crossroads/tools/johto_network_smoke.py"
    sys.path.insert(0,str(wrapper.parent))
    sys.argv=[str(wrapper),"--save",str(battery),"--library",str(args.library.resolve()),"--output",str(private/"controller")]
    text=wrapper.read_text()
    marker="plans=json.loads("
    assert text.count(marker)==1
    game={"__name__":"__main__","__file__":str(wrapper)}
    exec(compile(text.split(marker)[0],str(wrapper),"exec"),game)
    game["dry_only"]=True
    read,key,frames,lib,walk,go,warp,border,pos,current,maps,syms,sb,close=(
        game[k] for k in ("read","key","frames","lib","walk","go","warp","border","pos","current","maps","syms","sb","close")
    )
    cases=[]

    def capture(label,**details):
        name=label+".png"
        assert lib.emu_image(str(out/name).encode())
        cases.append(dict(name=label,map=current(),pos=pos(),image=name,**details))
        print(label,current(),pos(),flush=True)

    def payload():
        def memory(addr,n):
            return bytes(read(addr+i,1) for i in range(n))
        count=read(read("gPlayerPartyCountPtr"),1)
        seed=read(read("gSaveBlock2Ptr")+0xac)
        save=sb()
        return (
            read(save+0x1590,2),
            memory(read("gPlayerPartyPtr"),count*100),
            memory(read("gPokemonStoragePtr"),0x83d0),
            memory(save+0x1270,300),
            read(save+0x490)^seed,
            tuple((read(save+0x560+i*4,2),read(save+0x562+i*4,2)^(seed&65535)) for i in range(186)),
        )

    def save_reload(label):
        before=payload()
        position=(current(),pos())
        frames(90)
        key(8)
        frames(90)
        for _ in range(12):
            cursor=read("sStartMenuCursorPos",1)
            if read(syms["sCurrentStartMenuActions"]+cursor,1)==5:
                break
            key(128)
        else:
            raise AssertionError("Save menu missing")
        key(1)
        for _ in range(8):
            frames(180)
            key(1)
        for _ in range(3):
            frames(120)
            key(2)
        assert read(syms["gMain"]+4)==syms["CB2_Overworld"]|1
        new=private/(label+".sav")
        assert lib.emu_save(str(new).encode(),0)
        assert lib.emu_init(str(rom).encode()) and lib.emu_save(str(new).encode(),1)
        frames(4500)
        key(8)
        frames(180)
        key(1)
        frames(300)
        assert read(syms["gMain"]+4)==syms["CB2_Overworld"]|1
        assert (current(),pos())==position and payload()==before
        game["write"]("sWildEncountersDisabled",1,1)
        capture(label,save_menu_and_cold_continue=True,party_storage_flags_bag_unchanged=True)

    def interact(x,y,face,point,close_text=True):
        walk(point)
        start=pos()
        frames(1,face)
        frames(20)
        assert pos()==start,(x,y,start,pos())
        key(1)
        frames(120)
        assert read("sLockFieldControls",1),(current(),x,y)
        if close_text:
            close()

    def connection(dst):
        target=maps[dst]["id"]
        c=next(edge for edge in maps[current()]["connections"] if edge["map"]==target)
        border(c)
        assert current()==dst,(current(),dst)

    if args.capture_legacy:
        for label,(n,point) in LEGACY.items():
            go(n)
            walk(point)
            capture(label)
            save_reload(label+"-save")
    elif args.legacy:
        n,previous=LEGACY[args.legacy]
        assert current()==n and pos()!=previous
        assert game["safe"](n,pos()) and pos() not in game["active_warps"](n)
        capture(args.legacy,from_pos=previous)
        x,y=pos()
        walk(next(p for p in ((x+1,y),(x,y+1),(x-1,y),(x,y-1))
                  if game["safe"](n,p) and p not in game["active_warps"](n)))
        capture(args.legacy+"-move")
    elif args.district:
        from underworks_controller_smoke import tour
        tour(game,capture,save_reload,interact,connection,out)
    elif args.migration:
        assert current()==LAKE
        mode=args.migration
        expected_mode=mode=="surf"
        swimming=bool(read("gPlayerAvatar",1)&8)
        assert swimming==expected_mode,(mode,swimming,pos())
        lake_layout=game["layouts"][maps[LAKE]["layout"]]
        mask=(root/"data/layouts/BlackLedgerLakeOfRage/continue.bin").read_bytes()
        x,y=pos()
        assert mask[y*lake_layout["width"]+x]==(2 if swimming else 5),(pos(),mode)
        if swimming:
            assert pos()==(18,18)
        else:
            assert pos()!=((7,17) if mode=="walk" else (22,16))
        capture("old-lake-continue",mode=mode)
        if swimming:
            game["dry_only"]=False
            walk((19,18))
        else:
            n=current()
            w,h=game["size"][n]
            x,y=pos()
            adjacent=next(pt for pt in ((x,y+1),(x+1,y),(x-1,y),(x,y-1))
                          if 0<=pt[0]<w and 0<=pt[1]<h and game["safe"](n,pt)
                          and pt not in game["active_warps"](n))
            walk(adjacent)
        capture("old-lake-walk-away")
        save_reload("fresh-lake-save")
    else:
        go(LAKE)
        old=maps[LAKE]["warp_events"]
        assert [e["dest_map"] for e in old]==[maps[RANGER]["id"],maps["LakeOfRage_FishingHouse"]["id"]]
        warp(0)
        assert current()==RANGER
        interact(3,4,64,(3,5))
        capture("ranger-hut-and-register")
        save_reload("ranger-hut-save")
        warp(0)
        assert current()==LAKE
        walk((39,38))
        capture("ranger-door-return")
        connection(RIDGE)
        connection(TOWN)
        for i,room in ((0,CENTER),(1,MART),(3,RESIDENCE),(4,"MahoganyTown_Workshop"),(6,YARD)):
            warp(i)
            assert current()==room
            if room==YARD:
                interact(3,5,64,(3,6))
                save_reload("supply-office-save")
            if room==CENTER:
                interact(7,2,64,(7,4))
            if room==MART:
                interact(1,3,32,(3,3),close_text=False)
                for _ in range(3):
                    key(2)
                    frames(120)
                assert not read("sLockFieldControls",1)
            capture("town-room-"+room)
            warp(0)
            assert current()==TOWN
        connection(RIDGE)
        connection(LAKE)
        connection(RIDGE)
        connection(TOWN)
        connection(ROAD)
        for floor,moor in enumerate(MORTAR):
            # The first entry traverses the entire cave chain. Returning from
            # the east then exercises the middle door and final lower portal.
            if floor==0:
                warp(0)
            assert current()==moor
            capture("mortar-floor-"+str(floor+1))
            if floor<3:
                warp(0 if floor==0 else 1)
        warp(1)
        assert current()==ROAD
        warp(2)
        assert current()==MORTAR[3]
        warp(0)
        warp(0)
        assert current()==MORTAR[1]
        warp(2)
        assert current()==ROAD
        warp(1)
        assert current()==MORTAR[1]
        warp(0)
        assert current()==MORTAR[0]
        warp(1)
        assert current()==ROAD
        connection(TOWN)
        capture("route42-mahogany-return")
        warp(0)
        assert current()==CENTER
        interact(2,3,64,(2,4))
        assert read("sJohtoTestAccess",1)
        warp(0)
        connection(RIDGE)
        connection(LAKE)
        game["dry_only"]=False
        walk((18,18))
        assert read("gPlayerAvatar",1)&8
        capture("lake-surf")
        walk((19,18))
        assert not read("gPlayerAvatar",1)&8
        capture("lake-island-dismount")
        save_reload("lake-island-save")
    assert digest(args.save)==input_hash and digest(rom)==args.rom_sha256
    result=dict(rom_sha256=args.rom_sha256,input_sha256=input_hash,input_unchanged=True,
                method="Normal controller actions. Random encounters suppressed in test RAM.",
                cases=cases,warps=game["warp_trials"],result="PASS")
    (out/"results.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main()
