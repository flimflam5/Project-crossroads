"""Exercise the original woodland district through mGBA controller input."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from build_johto_forest import AZALEA, DAYCARE, FOREST, GATE, PARK, PARK_ROAD, PAVILION, RANCH


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--save", type=Path, required=True)
    p.add_argument("--library", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--rom-sha256", required=True)
    p.add_argument("--legacy", type=Path)
    a = p.parse_args()
    root, out = a.root.resolve(), a.output.resolve()
    rom = root/"pokeemerald.gba"
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest(rom) == a.rom_sha256
    old_digest = digest(a.save)
    out.mkdir(parents=True, exist_ok=False)
    walker = root/"crossroads/tools/johto_network_smoke.py"
    sys.path.insert(0,str(walker.parent))
    source = walker.read_text()
    marker = 'plans=json.loads('
    assert source.count(marker) == 1
    setup = compile(source.split(marker)[0],str(walker),"exec")
    cases = []
    with tempfile.TemporaryDirectory(prefix="ledger-southeast-native-") as temp:
        private = Path(temp)
        battery = private/"starting-copy.sav"
        shutil.copyfile(a.save,battery)
        sys.argv=[walker.name,"--save",str(battery),"--library",str(a.library.resolve()),
                  "--output",str(private/"runner")]
        game={"__file__":str(walker),"__name__":"__main__"}
        previous_error_hook = sys.excepthook
        exec(setup,game)
        sys.excepthook = previous_error_hook
        game["dry_only"]=True
        frames,key,read,positions,current,walk,warp,lib,syms,maps,sb=(game[n] for n in (
            "frames","key","read","pos","current","walk","warp","lib","syms","maps","sb"))
        recorded = []
        counter=0
        def capture(label):
            path=out/(label+".png")
            assert lib.emu_image(str(path).encode())
            return path.name
        def crossing(destination):
            route=current()
            c=next(item for item in maps[route]["connections"] if item["map"]==maps[destination]["id"])
            game["border"](c)
            assert current()==destination
            cases.append(dict(case="scrolling_connection",source=route,destination=destination,arrival=positions()))
        def crossing_width(destination, lanes):
            route=current()
            edge=next(e for e in maps[route]["connections"] if e["map"]==maps[destination]["id"])
            direction=edge["direction"]
            forward,back={"up":(64,128),"down":(128,64),"left":(32,16),"right":(16,32)}[direction]
            width,height=game["size"][route]
            for lane in lanes:
                point=((lane,0) if direction=="up" else (lane,height-1) if direction=="down"
                       else (0,lane) if direction=="left" else (width-1,lane))
                walk(point)
                frames(16,forward);frames(70)
                assert current()==destination,(route,destination,point,current(),positions())
                arrival=positions()
                frames(16,back);frames(70)
                assert (current(),positions())==(route,point),(route,destination,point,current(),positions())
                cases.append(dict(case="matched_lane_both_directions",source=route,destination=destination,
                                  from_point=point,arrival=arrival))
        def enter(destination, lane=0):
            route=current()
            matching=[i for i,e in enumerate(maps[route]["warp_events"]) if e["dest_map"]==maps[destination]["id"]]
            index=matching[lane]
            warp(index)
            assert current()==destination
            cases.append(dict(case="door_or_ladder",source=route,leaf=index,destination=destination,arrival=positions()))
        def talk(point,direction,label):
            walk(point)
            frames(36);frames(1,direction);frames(24);key(1);frames(150)
            assert read("sLockFieldControls",1)
            cases.append(dict(case="interaction",map=current(),point=point,image=capture(label)))
            for _ in range(14):
                if not read("sLockFieldControls",1):
                    return
                key(2);frames(100)
            game["close"]()
        def snap_segment():
            nonlocal counter
            name=private/f"movie-{counter:04}.png"
            assert lib.emu_image(str(name).encode())
            counter+=1
        def movie_frames(n=60,k=0):
            while n:
                step=min(5,n)
                frames(step,k)
                snap_segment()
                n-=step

        def cold(path):
            assert lib.emu_init(str(rom).encode()) and lib.emu_save(str(path).encode(),1)
            frames(4500)
            assert read(syms["gMain"]+4)==syms["CB2_BlackLedgerTitle"]|1
            key(8);frames(180);key(1);frames(300)
            assert read(syms["gMain"]+4)==syms["CB2_Overworld"]|1
            game["write"]("sWildEncountersDisabled",1,1)
        def payload():
            count=read(read("gPlayerPartyCountPtr"),1)
            enckey=read(read("gSaveBlock2Ptr")+0xAC)
            memory=lambda start,length: bytes(read(start+i,1) for i in range(length))
            return (read(sb()+0x1590,2),count,
                    memory(read("gPlayerPartyPtr"),count*100),
                    memory(read("gPokemonStoragePtr"),0x83D0),
                    memory(sb()+0x1270,300),read(sb()+0x490)^enckey,
                    tuple((read(sb()+0x560+i*4,2),read(sb()+0x562+i*4,2)^(enckey&65535)) for i in range(186)))
        def save_and_continue(label, exit_step):
            location, point, before=current(),positions(),payload()
            key(8);frames(90)
            for _ in range(12):
                if read(syms["sCurrentStartMenuActions"]+read("sStartMenuCursorPos",1),1)==5:
                    break
                key(128)
            else:
                raise AssertionError("Native Save is unavailable")
            key(1)
            for _ in range(8):
                frames(180)
                key(1)
            for _ in range(3):
                frames(120)
                key(2)
            assert read(syms["gMain"]+4)==syms["CB2_Overworld"]|1
            file=private/(label+".sav")
            assert lib.emu_save(str(file).encode(),0)
            cold(file)
            assert (current(),positions(),payload())==(location,point,before)
            image=capture(label+"-cold-continue")
            walk(exit_step)
            assert positions()==exit_step
            cases.append(dict(case="native_save_cold_continue",map=location,position=point,
                              walk_away=exit_step,preserved_payload=True,image=image))

        game["go"](AZALEA)
        for interior,leaves in (("AzaleaTown_Residence",1),("AzaleaTown_Workshop",1),
                                ("AzaleaTown_CharcoalKiln",1),("AzaleaTown_Gym",2)):
            for leaf in range(leaves):
                enter(interior,leaf)
                capture(interior+f"-entry-{leaf}")
                if interior in ("AzaleaTown_Residence", "AzaleaTown_Workshop"):
                    walk((6, 8))
                    capture(interior+"-furnished-floor")
                enter(AZALEA,leaf)
        enter("SlowpokeWell_1F")
        capture("SlowpokeWell-upper-pool")
        enter("SlowpokeWell_2F")
        capture("SlowpokeWell-deep-channel")
        walk((5,17))
        save_and_continue("SlowpokeWell-lower", (4,17))
        enter("SlowpokeWell_1F")
        enter(AZALEA)
        crossing_width(FOREST,range(21,24))
        crossing(FOREST)
        capture("IlexForest-east-firebreak")
        # Target both solid borders from their public edge using normal steps.
        for point,button in (((9,11),64),((34,25),128)):
            walk(point)
            frames(35,button);frames(46)
            assert current()==FOREST and positions()==point,(point,positions())
            cases.append(dict(case="tree_boundary",map=FOREST,position=point,direction=button))
        game["frames"]=movie_frames
        try:
            enter(GATE)
            enter(RANCH,1)
        finally:
            game["frames"]=frames
        capture("Route34-gate-return")
        enter(GATE)
        enter(FOREST,1)
        enter(GATE)
        enter(FOREST,0)
        enter(GATE)
        enter(RANCH,0)
        # Both leaves of the daylight interior exit and both workers.
        for leaf in (0,1):
            enter(DAYCARE)
            if leaf==0:
                talk((5,6),64,"Route34-daycare-service-prompt")
            enter(RANCH,leaf)
        talk((9,13),32,"Route34-daycare-exterior-worker")
        walk((13, 3))
        save_and_continue("Route34-north", (14,3))
        crossing_width("GoldenrodCity",range(13,16))
        crossing("GoldenrodCity")
        crossing(PARK_ROAD)
        capture("Route35-climb")
        crossing_width(PARK,range(13,16))
        crossing(PARK)
        for leaf in (0,1):
            enter(PAVILION)
            capture("NationalPark-pavilion")
            enter(PARK,leaf)
        for leaf in (0,1,2):
            enter("JohtoRoute36_ParkGate",leaf)
            enter(PARK,leaf)
        crossing(PARK_ROAD)
        crossing("GoldenrodCity")
        crossing(RANCH)
        assert digest(a.save)==old_digest and digest(rom)==a.rom_sha256
        if a.legacy:
            spec=json.loads((a.legacy/"provenance.json").read_text())
            for row in spec["trials"]:
                original=a.legacy/(row["area"]+".sav")
                assert digest(original)==row["sha256"]
                trial=private/(row["area"]+"-old.sav")
                shutil.copyfile(original,trial)
                cold(trial)
                assert current()==row["area"] and list(positions())!=row["point"]
                x,y=positions()
                area=current()
                landing=game["raw"][area][y*game["size"][area][0]+x]
                assert landing>>12==3 and not landing&0x0C00
                assert read("gPlayerAvatar",1)&8==0
                new=next(q for q in ((x,y+1),(x+1,y),(x,y-1),(x-1,y))
                         if game["safe"](area,q) and q not in game["active_warps"](area))
                walk(new)
                assert current()==area and positions()==new and digest(original)==row["sha256"]
                cases.append(dict(case="older_ground_save_now_water",map=area,old=row["point"],
                                  dry_landing=(x,y),walk_away=new,image=capture(area+"-migrated")))
        if counter and shutil.which("ffmpeg"):
            subprocess.run(["ffmpeg","-v","error","-framerate","12","-i",str(private/"movie-%04d.png"),
                            "-vf","scale=480:320:flags=neighbor","-pix_fmt","yuv420p",
                            "-movflags","+faststart",str(out/"Ilex-gate-walk.mp4")],check=True)
    (out/"coverage.json").write_text(json.dumps(dict(rom_sha256=a.rom_sha256, test="normal mGBA buttons",
            wild_encounters_disabled_in_test_ram=True, originals_unchanged=True, records=cases),indent=2)+"\n")
    print(f"{len(cases)} controller cases passed for the original southeast maps.")


if __name__ == "__main__":
    main()
