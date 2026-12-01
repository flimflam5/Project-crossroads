#!/usr/bin/env python3
"""Walk Route 31 with a copied PR25 battery, normal keys and a native framebuffer."""
import argparse
import hashlib
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--root", type=Path, default=ROOT)
parser.add_argument("--save", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument("--library", required=True)
parser.add_argument("--rom-sha256", required=True)
opts = parser.parse_args()
ROOT = opts.root.resolve()
out = opts.output.resolve()
out.mkdir(parents=True, exist_ok=True)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(ROOT/"pokeemerald.gba") == opts.rom_sha256
original = digest(opts.save)
trial = out/"input-copy.sav"
assert opts.save.resolve() != trial
shutil.copyfile(opts.save, trial)
network = ROOT/"crossroads/tools/johto_network_smoke.py"
sys.argv = [str(network), "--save", str(trial), "--library", opts.library,
            "--output", str(out/"tour"), "--targets", ""]
sys.path.insert(0, str(network.parent))
d = runpy.run_path(str(network))
walk, warp, go, frames, key, read, current, pos, lib = (
    d[n] for n in ("walk", "warp", "go", "frames", "key", "read", "current", "pos", "lib"))
state = walk.__globals__
state["dry_only"] = True
UP, DOWN, RIGHT, LEFT = 64, 128, 16, 32
ROUTE, SOUTH = "JohtoRoute31", "JohtoRoute30"
GATE, CAVE = "VioletCity_EastGate", "DarkCave_1F"
cases = []


def checkpoint(label):
    cases.append(dict(case=label, map=current(), position=pos()))
    (out/"results.json").write_text(json.dumps(dict(rom_sha256=opts.rom_sha256,
        original_battery_unchanged=digest(opts.save)==original, cases=cases,
        method="Native mGBA with controller input. Wild encounters disabled in RAM. Surf enabled at the Olivine Survey desk."), indent=2)+"\n")
    print(label, current(), pos(), flush=True)


def screenshot(label):
    frames(40)
    assert lib.emu_image(str(out/(label+".png")).encode())


def step(direction, destination=None, point=None):
    frames(16, direction)
    frames(90)
    if destination:
        assert current() == destination, (destination, current(), pos())
    if point:
        assert pos() == point, (current(), pos(), point)


def record(label, action):
    folder = out/(label+"-frames")
    folder.mkdir(exist_ok=True)
    count = 0
    def capture(n=60, k=0):
        nonlocal count
        while n:
            sample = min(n, 4)
            frames(sample, k)
            n -= sample
            assert lib.emu_image(str(folder/f"{count:04d}.png").encode())
            count += 1
    state["frames"] = capture
    try:
        action()
    finally:
        state["frames"] = frames
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate",
                    "15", "-i", str(folder/"%04d.png"), "-pix_fmt", "yuv420p",
                    str(out/(label+".mp4"))], check=True)


for name in ("JohtoRoute39","JohtoRoute38","EcruteakCity","JohtoRoute37","JohtoRoute36",
             "VioletCity_WestGate","VioletCity",GATE,ROUTE):
    go(name)
checkpoint("Normal journey from Olivine through Violet")
for y in (13,14):
    walk((7,y))
    screenshot(f"gate-leaf-{y}")
    def cross_gate():
        state["frames"](16, LEFT)
        state["frames"](180)
        assert current()==GATE
        walk((8,7))
        warp(1)
        assert current()==ROUTE and pos() in ((6,14),(7,14)), pos()
        walk((8,14))
    record(f"gate-roundtrip-{y}", cross_gate)
    checkpoint(f"Gate leaf y={y} entered, walked away inside, returned and walked away outside")
walk((53,14))
screenshot("dark-cave-approach")
def cross_cave():
    warp(0)
    assert current()==CAVE
    walk((10,17))
    warp(1)
    assert current()==ROUTE
    walk((53,15))
record("dark-cave-roundtrip", cross_cave)
checkpoint("Dark Cave mouth and return")
for x in (38,39,40):
    walk((x,31))
    step(DOWN,SOUTH,(x-32,0))
    walk((x-32,1))
    walk((x-32,0))
    step(UP,ROUTE,(x,31))
    walk((x,30))
    checkpoint(f"Route 30 entrance x={x} crossed in both directions")
screenshot("route30-facing-north")
for point, direction in [((46,12),UP),((55,15),RIGHT),((19,10),UP),((25,12),UP)]:
    # Source obstacle probes are verified against the actual step and position.
    x,y=point
    delta={RIGHT:(1,0),LEFT:(-1,0),DOWN:(0,1),UP:(0,-1)}[direction]
    target=(x+delta[0],y+delta[1])
    assert d["safe"](ROUTE, point) and not d["safe"](ROUTE,target), (point,target)
    walk(point)
    step(direction,ROUTE,point)
    checkpoint(f"Blocked obstacle at {target}")
for point, direction, landing in [((20,15),RIGHT,(22,15)),((10,17),DOWN,(10,19))]:
    walk(point)
    frames(1,direction)
    frames(85)
    if pos()==point:  # A fresh direction can turn Joe before his next step.
        frames(16,direction)
        frames(85)
    assert pos()==landing, (point,landing,pos())
    step({RIGHT:LEFT,DOWN:UP}[direction],ROUTE,landing)
    checkpoint(f"One-way ledge jump from {point} to {landing} and blocked reverse")
for x,y,dy in [(10,12,1),(51,14,1),(23,17,1),(52,17,1),(28,15,1),(16,12,1),(26,15,1)]:
    around=[((x,y+dy),UP),((x-1,y),RIGHT),((x+1,y),LEFT),((x,y-1),DOWN)]
    q,direction=next((q,k) for q,k in around if q not in d['active_warps'](ROUTE) and d['path'](ROUTE,q) is not None)
    walk(q)
    frames(1,direction)
    frames(20)
    key(1)
    frames(120)
    assert read("sLockFieldControls",1), (x,y,pos())
    screenshot(f"interaction-{x}-{y}")
    d["close"]()
    checkpoint(f"Spoke or read at {(x,y)}")
walk((27,13))
state["dry_only"]=False
def surf():
    walk((27,11))
    assert read("gPlayerAvatar",1)&8
    screenshot("joe-surfing-pond")
    walk((27,13))
    assert not read("gPlayerAvatar",1)&8
record("pond-surf-and-dismount",surf)
checkpoint("Joe mounted Surf, crossed pond water and dismounted")
assert digest(opts.save)==original and digest(ROOT/"pokeemerald.gba")==opts.rom_sha256
