#!/usr/bin/env python3
"""Exercise every aligned Route 37 border, HGSS ledge, sign and fruit on a named ROM."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
p.add_argument("--save", type=Path, required=True)
p.add_argument("--rom-sha256", required=True)
p.add_argument("--output", type=Path, required=True)
p.add_argument("--library", type=Path, required=True)
opts = p.parse_args()
root, out = opts.root.resolve(), opts.output.resolve()
out.mkdir(exist_ok=True, parents=True)
digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
assert digest(root / "pokeemerald.gba") == opts.rom_sha256
original = digest(opts.save)
trial = out / "copy.sav"
assert trial.resolve() != opts.save.resolve()
shutil.copyfile(opts.save, trial)
network = root / "crossroads/tools/johto_network_smoke.py"
sys.argv = [str(network), "--save", str(trial), "--library", str(opts.library),
            "--output", str(out / "tour"), "--targets", ""]
sys.path.insert(0, str(network.parent))
d = runpy.run_path(str(network))
walk, frames, pos, current, read, lib = (d[k] for k in ("walk","frames","pos","current","read","lib"))
state = walk.__globals__
state["dry_only"] = True
ROUTE = "JohtoRoute37"
UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16
trials = []
shots = []


def passed(label):
    trials.append(dict(check=label, map=current(), position=pos()))
    print(label, current(), pos(), flush=True)


def snap(label):
    assert lib.emu_image(str(out / (label + ".png")).encode())
    shots.append(label)


def step(key, dest, target):
    state["frames"](16, key)
    state["frames"](80)
    assert current() == dest and pos() == target, (current(), pos(), dest, target)


def record(label, action):
    folder = out / (label + "-frames")
    folder.mkdir(exist_ok=True)
    n = 0
    def capture(t=60, k=0):
        nonlocal n
        while t:
            chunk = min(4,t)
            frames(chunk,k)
            assert lib.emu_image(str(folder / f"{n:04d}.png").encode())
            n += 1
            t -= chunk
    state["frames"] = capture
    try:
        action()
    finally:
        state["frames"] = frames
    subprocess.run(["ffmpeg","-loglevel","error","-y","-framerate","15","-i",str(folder/"%04d.png"),
                    "-pix_fmt","yuv420p",str(out / (label + ".mp4"))], check=True)


for name in ("JohtoRoute39", "JohtoRoute38", "EcruteakCity", ROUTE):
    d["go"](name)
for name, label, face, reversed_face in (("EcruteakCity","ecruteak",UP,DOWN),
                                         ("JohtoRoute36","route36",DOWN,UP)):
    peer_width, peer_height = d["size"][name]
    offset = -next(c["offset"] for c in d["maps"][ROUTE]["connections"] if c["map"] == d["maps"][name]["id"])
    sy, ty, dy = (0,peer_height-1,1) if face == UP else (38,0,-1)
    active = [x for x in range(39) if d["safe"](ROUTE,(x,sy)) and d["safe"](name,(x+offset,ty))]
    assert active and (name != "EcruteakCity" or active == [13,14,15]), active
    if name == "JohtoRoute36":
        assert active == list(range(11,23)), ("Partially obstructed Route 36 connection", active)
    for i,x in enumerate(active):
        walk((x,sy))
        def cross():
            step(face, name, (x+offset,ty))
            walk((x+offset,ty-dy))
            walk((x+offset,ty))
            step(reversed_face, ROUTE, (x,sy))
            walk((x,sy+dy))
        if i == len(active)//2:
            record(label + "-roundtrip",cross)
            snap(label + "-arrival")
        else:
            cross()
        passed(f"{label} segment x={x} two-way with walk-away")
for i,(x,y) in enumerate([(23,13),(24,13)] + [(x,20) for x in [9,10,11,12,15,16,17,18]]):
    walk((x,y-1))
    def jump():
        state["frames"](1,DOWN)
        state["frames"](65)
        if pos() == (x,y-1):
            state["frames"](16,DOWN)
            state["frames"](80)
        assert pos() == (x,y+1), (pos(),(x,y+1))
        step(UP, ROUTE, (x,y+1))
    if i == 0:
        record("one-way-ledge", jump)
    else:
        jump()
    passed(f"HGSS ledge {(x,y)} jumped south and blocked north")
for name, point, art in (
        ("route-sign",(11,13),None), ("dig-tip",(23,37),None), ("resident",(17,23),None),
        ("red-apricorn",(24,17),(0x3f10,0x1173,"Pink","Route37")),
        ("blue-apricorn",(29,17),(0x3f11,0x1173,"Black","Route37")),
        ("black-apricorn",(27,19),(0x3f0f,0x1172,"Black","Route33"))):
    x,y = point
    choices = [((x,y+1),UP),((x-1,y),RIGHT),((x+1,y),LEFT),((x,y-1),DOWN)]
    near,key = next((q,k) for q,k in choices if d["path"](ROUTE,q) is not None)
    walk(near)
    step(key,ROUTE,near)
    if art:
        graphics_id,tag,picture,variant = art
        syms = d["syms"]
        actor, = [b for j in range(16) if read(b := syms["gObjectEvents"]+36*j,1)&1
                  and (read(b+16,2)-7,read(b+18,2)-7) == point]
        assert read(actor+4,2) == graphics_id
        sprite = syms["gSprites"] + 68 * read(actor+35,1)
        assert read(sprite+0x3e,1)&5 == 1
        tile, pal = read(sprite+4,2)&1023, read(sprite+4,2)>>12
        assert read(syms["sSpritePaletteTags"]+2*pal,2) == tag
        def data(base,size):
            return bytes(read(base+i,1) for i in range(size))
        assert data(0x06010000+32*tile,128) == data(syms["gObjectEventPic_Route33Apricorn"+picture],128)
        assert data(syms["gPlttBufferUnfaded"]+514+32*pal,30) == data(syms["gObjectEventPal_"+variant+"Apricorn"]+2,30)
        passed(name + " live tile and palette")
    snap(name+"-approach")
    d["key"](1)
    frames(120)
    assert read("sLockFieldControls",1), (name,point,pos())
    snap(name+"-text")
    d["close"]()
    passed(name+" collision and interaction")
assert original == digest(opts.save) and opts.rom_sha256 == digest(root/"pokeemerald.gba")
(out/"results.json").write_text(json.dumps(dict(rom_sha256=opts.rom_sha256, source_battery_unchanged=True,
        checks=trials, screenshots=shots, method="Native mGBA, normal controller movement. Wild encounters disabled in emulator RAM."), indent=2)+"\n")
