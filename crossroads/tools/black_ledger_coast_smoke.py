#!/usr/bin/env python3
"""Exercise the original coast, all four caverns and Cianwood services in mGBA."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from player_sprite_visibility import visible_pixels

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
p.add_argument("--save", type=Path, required=True)
p.add_argument("--library", required=True)
p.add_argument("--sha256", required=True)
p.add_argument("--revision", help="Full source revision for a frozen ROM without a git checkout")
p.add_argument("--output", type=Path, required=True)
a = p.parse_args()
R, output = a.root.resolve(), a.output.resolve()
output.mkdir(parents=True, exist_ok=True)
trial = output / "input-copy.sav"
assert a.save.resolve() != trial

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

rom = R / "pokeemerald.gba"
assert sha(rom) == a.sha256
source_battery = sha(a.save)
shutil.copyfile(a.save, trial)
if a.revision:
    assert re.fullmatch(r"[0-9a-f]{40}", a.revision)
    revision = a.revision
else:
    provenance = subprocess.run(["git", "rev-parse", "HEAD"], cwd=R,
                                capture_output=True, text=True, check=False)
    revision = provenance.stdout.strip() if provenance.returncode == 0 else None
driver = R / "crossroads/tools/johto_network_smoke.py"
sys.path.insert(0, str(driver.parent))
sys.argv = [driver.name, "--save", str(trial), "--output", str(output/"driver"),
            "--library", a.library, "--targets", ""]
source = driver.read_text()
marker = "plans=json.loads("
assert source.count(marker) == 1
d = {"__file__": str(driver), "__name__": "__main__"}
exec(compile(source.split(marker)[0], str(driver), "exec"), d)
go, walk, warp, border, current, pos, frames, key, read, lib, close, syms = [
    d[n] for n in ("go","walk","warp","border","current","pos","frames","key",
                  "read","lib","close","syms")
]
records = []
route40, route41, city = "JohtoRoute40", "JohtoRoute41", "CianwoodCity"
caves = [f"WhirlIslands_{i}F" for i in range(1,5)]
city_before = current()

def view(label, expected=None, *, opacity=True):
    if expected is not None:
        assert current() == expected, (label, current(), expected)
    path = output/(label+".png")
    assert lib.emu_image(str(path).encode())
    row = dict(case=label, map=current(), position=pos(), frame=path.name)
    if opacity:
        got, want = visible_pixels(path, syms, read)
        assert got == want, (label,pos(),got,want)
        row.update(visible_joe_pixels=got)
    records.append(row)

def move_map(target):
    edge=next(e for e in d["maps"][current()]["connections"] or []
              if d["ids"][e["map"]]==target)
    border(edge)
    assert current() == target

def round_warp(index, expected):
    origin = current()
    event = d["maps"][origin]["warp_events"][index]
    warp(index)
    assert current() == expected
    view(f"{origin}-door-{index}-destination")
    warp(int(event["dest_warp_id"]))
    view(f"{origin}-door-{index}-return",origin)

def talk(point, direction):
    walk(point)
    frames(1,direction)
    frames(30)
    key(1)
    frames(120)
    assert read("sLockFieldControls",1), (current(),pos(),"Interaction missing")

def close_message():
    close()
    assert not read("sLockFieldControls",1)

def walls_stop(label, probes):
    area = current()
    for point, direction in probes:
        walk(point)
        frames(36, direction)
        frames(30)
        assert current() == area and pos() == point, (label, point, current(), pos())
        view(f"{label}-{point[0]}-{point[1]}",area)
        records[-1]["blocked_input"] = direction

def record_walk(label, destination):
    folder=output/label
    folder.mkdir(exist_ok=True)
    index=0
    def record(count=60,buttons=0):
        nonlocal index
        while count:
            step=min(count,6)
            frames(step,buttons)
            assert lib.emu_image(str(folder/f"{index:04d}.png").encode())
            index+=1
            count-=step
    d["frames"]=record
    try:
        walk(destination)
    finally:
        d["frames"]=frames
    subprocess.run([
        "ffmpeg","-loglevel","error","-y","-framerate","10","-i",str(folder/"%04d.png"),
        "-filter_threads","1","-threads","1",
        "-vf","scale=480:320:flags=neighbor","-pix_fmt","yuv420p",str(output/(label+".mp4")),
    ],check=True)

def save_continue(label):
    location = current(), pos()
    count = read(read("gPlayerPartyCountPtr"),1)
    party = read("gPlayerPartyPtr")
    payload = bytes(read(party+i,1) for i in range(count*100))
    key(8)
    frames(90)
    for _ in range(12):
        cursor = read("sStartMenuCursorPos",1)
        if read(syms["sCurrentStartMenuActions"]+cursor,1)==5:
            break
        key(128)
    else:
        raise AssertionError("Native Save missing")
    key(1)
    for _ in range(8):
        frames(180)
        key(1)
    for _ in range(3):
        frames(120)
        key(2)
    saved=output/(label+".sav")
    assert lib.emu_save(str(saved).encode(),0)
    assert lib.emu_init(str(rom).encode())
    assert lib.emu_save(str(saved).encode(),1)
    frames(4500)
    key(8)
    frames(180)
    key(1)
    frames(300)
    assert (current(),pos())==location
    party=read("gPlayerPartyPtr")
    assert bytes(read(party+i,1) for i in range(count*100))==payload
    view(label)
    d["write"]("sWildEncountersDisabled",1,1)

assert city_before == "OlivineCity"
d["dry_only"] = True
walk((0,36))
frames(16,32)
frames(180)
assert current()==route40 and pos()==(31,26)
record_walk("route40-beach-walk",(14,26))
view("route40-dry-promenade")
walls_stop("route40-tree", [((9,19),16), ((12,19),32), ((10,18),128)])
walls_stop("route40-water-on-foot", [((5,14),32)])
if "FrontierPromenade" in d["maps"]:
    for x in (18,19,20):
        walk((x,0))
        frames(16,64)
        frames(180)
        assert current()=="FrontierPromenade" and pos()==(x,23)
        view(f"frontier-entry-lane-{x}")
        walk((x,22))
        walk((x,23))
        frames(16,128)
        frames(180)
        assert current()==route40 and pos()==(x,0)
        walk((x,1))
        view(f"frontier-return-lane-{x}")
    move_map("FrontierPromenade")
    round_warp(0,"FrontierVisitorGallery")
    warp(0)
    talk((14,7),64)
    view("frontier-visitor-desk")
    close_message()
    talk((9,10),64)
    view("frontier-lantern-exhibit")
    close_message()
    walk((3,10))
    frames(1,64)
    frames(20)
    key(1)
    frames(180)
    assert read(syms["gMain"]+4)==syms["CB2_Atlas"]|1
    selection=read("sAtlasSelection",1)
    key(16)
    frames(30)
    assert read("sAtlasSelection",1)!=selection
    view("frontier-atlas-selection",opacity=False)
    key(2)
    frames(180)
    assert read(syms["gMain"]+4)==syms["CB2_Overworld"]|1 and pos()==(3,10)
    warp(0)
    move_map(route40)
# Use the existing visible survey desk, never a debugger flag write. The
# published route remains subject to the game's normal Surf rules outside QA.
talk((14,27),128)
close_message()
assert read("sJohtoTestAccess",1)==1
d["dry_only"]=False
assert d["water_entries"] == 0
move_map(route41)
assert read("gPlayerAvatar",1)&8
view("route40-to-route41-surf",opacity=False)
for index, name in enumerate(caves):
    round_warp(index,name)
assert d["water_entries"] > 0

# Use each reciprocal stair explicitly, then return through the first mouth.
warp(0)
walls_stop("whirl-wall", [((3,8),32), ((2,9),32), ((6,11),128)])
for name, index in zip(caves[1:], (0,1,1)):
    warp(index)
    view(f"{name}-downstairs",name)
for name in caves[-2::-1]:
    warp(0)
    view(f"{name}-upstairs",name)
warp(1)
assert current()==route41

move_map(city)
assert read("gPlayerAvatar",1)&8
walk((43,24))
assert not read("gPlayerAvatar",1)&8
view("cianwood-dry-harbor")
d["dry_only"] = True
record_walk("cianwood-harbor-to-pharmacy",(18,34))
walls_stop("cianwood-pharmacy-wall", [((16,33),16), ((19,34),64), ((21,33),32)])
destinations = ("CianwoodCity_PokemonCenter_1F","CianwoodCity_Mart","CianwoodCity_Gym",
                "CianwoodCity_Residence","CianwoodCity_Workshop","CianwoodPharmacy",
                "CliffEdgeGate_1F","CianwoodCity_Gym")
for i,name in enumerate(destinations):
    round_warp(i,name)
warp(5)
talk((9,9),64)
view("cianwood-pharmacy-counter",opacity=False)
for _ in range(5):
    key(1)
    frames(180)
    if read(syms["gMain"]+4)==syms["CB2_BuyMenu"]|1:
        break
else:
    raise AssertionError("The dispensary never entered the native Buy screen")
stock=read(syms["sMartInfo"]+8)
count=read(syms["sMartInfo"]+12,2)
items=[read(stock+i*2,2) for i in range(count)]
if "Coast_CianwoodPharmacy_Stock" in syms:
    assert {39,40,41,42} <= set(items),items
view("cianwood-pharmacy-stock",opacity=False)
records[-1]["stock_item_ids"]=items
for _ in range(4):
    key(2)
    frames(180)
close_message()
save_continue("cianwood-pharmacy-save-continue")
warp(0)
assert current()==city
# A real cold Continue wipes survey access. The original Cianwood Center
# has its own test desk, so a new session need not use RAM flag writes.
warp(0)
talk((2,4),64)
close_message()
assert read("sJohtoTestAccess",1)==1
warp(1)
assert current()==city
d["dry_only"]=False
move_map(route41)
move_map(route40)
move_map("OlivineCity")
walk((4,36))
view("coast-to-olivine-return")
assert sha(a.save)==source_battery and sha(rom)==a.sha256
report=dict(source_revision=revision,rom_sha256=a.sha256,
            source_battery_sha256=source_battery,
            tests="Cold Continue from copied battery, real controller traversal and in-game Save. Wild encounters suppressed in test RAM. Surf survey toggled through original desks.",
            pass_=True, records=records, warp_trials=d["warp_trials"])
(output/"results.json").write_text(json.dumps(report,indent=2)+"\n")
print(f"Original Black Ledger coast controller tour PASS {len(records)} native frames")
