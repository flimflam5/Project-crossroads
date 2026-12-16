#!/usr/bin/env python3
"""Exercise both gate façades, contacts, city borders and ledges from a copied PR25 Route 29 save."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
ap.add_argument("--save", type=Path, required=True)
ap.add_argument("--output", type=Path, required=True)
ap.add_argument("--rom-sha256", required=True)
ap.add_argument("--library", required=True)
a = ap.parse_args()
root = a.root.resolve()
out = a.output.resolve()
out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(root / "pokeemerald.gba") == a.rom_sha256
origin = sha(a.save)
trial = out / "input-copy.sav"
assert trial.resolve() != a.save.resolve()
shutil.copyfile(a.save, trial)
driver = root / "crossroads/tools/johto_network_smoke.py"
sys.path.insert(0, str(driver.parent))
sys.argv = [
    str(driver),
    "--save",
    str(trial),
    "--library",
    a.library,
    "--output",
    str(out / "runner"),
    "--targets",
    "",
]
# Initialize the existing cold-Continue controller driver; this dry-land
# itinerary starts at the supplied old battery rather than the Survey desk.
source = driver.read_text()
start = "plans=json.loads("
assert source.count(start) == 1
d = {"__name__": "__main__", "__file__": str(driver)}
exec(compile(source.split(start)[0], str(driver), "exec"), d)
d["dry_only"] = True
walk, warp, frames, pos, cur, lib, read, key, close = [
    d[n]
    for n in ("walk", "warp", "frames", "pos", "current", "lib", "read", "key", "close")
]
R29, R46, GATE = "JohtoRoute29", "JohtoRoute46", "JohtoRoute29_Route46Gate"
UP, DOWN, RIGHT, LEFT = 64, 128, 16, 32
cases = []


def save_case(label):
    cases.append(dict(name=label, map=cur(), position=pos()))
    result = dict(
        rom_sha256=a.rom_sha256,
        source_battery_sha256=origin,
        source_battery_unchanged=sha(a.save) == origin,
        cases=cases,
        method="mGBA controller movement from copied PR25 save. Encounters suppressed in emulator RAM.",
    )
    (out / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(label, cur(), pos(), flush=True)


def image(label):
    frames(40)
    assert lib.emu_image(str(out / (label + ".png")).encode())


def push(k, expected_map, expected_position=None):
    d["frames"](16, k)
    d["frames"](160)
    assert cur() == expected_map, (k, cur(), pos(), expected_map)
    if expected_position:
        assert pos() == expected_position, (cur(), pos(), expected_position)


def interact(q, k, name):
    walk(q)
    frames(1, k)
    frames(30)
    key(1)
    frames(120)
    assert read("sLockFieldControls", 1), ("No conversation at", q)
    image(name)
    close()
    save_case(name)


def clip(label, action):
    folder = out / (label + "-frames")
    folder.mkdir(exist_ok=True)
    counter = 0

    def capture(n=60, k=0):
        nonlocal counter
        while n:
            step = min(n, 4)
            frames(step, k)
            n -= step
            assert lib.emu_image(str(folder / f"{counter:04d}.png").encode())
            counter += 1

    d["frames"] = capture
    try:
        action()
    finally:
        d["frames"] = frames
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            "15",
            "-i",
            str(folder / "%04d.png"),
            "-pix_fmt",
            "yuv420p",
            str(out / (label + ".mp4")),
        ],
        check=True,
    )


assert cur() == R29
save_case("Cold Continue from PR25")
for city in ("CherrygroveCity", "NewBarkTown"):
    c = next(c for c in d["maps"][R29]["connections"] if d["ids"][c["map"]] == city)
    rev = next(c for c in d["maps"][city]["connections"] if d["ids"][c["map"]] == R29)
    d["border"](c)
    assert cur() == city
    d["border"](rev)
    assert cur() == R29
    save_case("Round trip to " + city)
image("route29-east")
for x in (50, 51):
    walk((x, 6))
    image(f"route29-gate-leaf-{x}")

    def trial_front():
        push(UP, GATE)
        walk((5, 10))
        warp(0)
        assert cur() == R29
        walk((50, 7))

    clip(f"route29-gate-return-{x}", trial_front)
    save_case(f"Route 29 leaf {x} and return")
walk((50, 6))
push(UP, GATE)
walk((5, 7))
image("gate-aisle")
interact((3, 8), LEFT, "guard-at-counter")
interact((7, 7), UP, "young-hiker")
warp(1)
assert cur() == R46
walk((13, 32))
for x in (13, 14):
    walk((x, 33))
    image(f"route46-gate-leaf-{x}")

    def trial_rear():
        push(DOWN, GATE)
        walk((5, 5))
        warp(1)
        assert cur() == R46
        walk((13, 32))

    clip(f"route46-gate-return-{x}", trial_rear)
    save_case(f"Route 46 leaf {x} and return")
walk((14, 33))
push(DOWN, GATE)
warp(0)
assert cur() == R29
walk((51, 7))
save_case("Route 46 through gate to Route 29")
for x in (5, 86):
    interact((x, 14), UP, f"route29-sign-{x}")
for x, y, tag in [
    (32, 20, "resident"),
    (50, 26, "youngster"),
    (46, 8, "gate-guide"),
    (24, 11, "grass-guide"),
    (20, 8, "apricorn"),
]:
    approaches = [
        ((x, y + 1), UP),
        ((x - 1, y), RIGHT),
        ((x + 1, y), LEFT),
        ((x, y - 1), DOWN),
    ]
    q, direction = next((q, k) for q, k in approaches if d["path"](R29, q) is not None)
    interact(q, direction, "route29-" + tag)
w, h = d["size"][R29]
tried = set()
for y in range(1, h - 2):
    for x in range(1, w - 2):
        behavior = d["behavior"](R29, x, y)
        if behavior not in (0x38, 0x39, 0x3B) or behavior in tried:
            continue
        dx, dy, k, back = {
            0x38: (1, 0, RIGHT, LEFT),
            0x39: (-1, 0, LEFT, RIGHT),
            0x3B: (0, 1, DOWN, UP),
        }[behavior]
        start, landing = (x - dx, y - dy), (x + dx, y + dy)
        if (
            not d["safe"](R29, start)
            or not d["safe"](R29, landing)
            or d["path"](R29, start) is None
        ):
            continue
        walk(start)
        frames(1, k)
        frames(70)
        if pos() == start:
            frames(16, k)
            frames(70)
        assert pos() == landing, (start, landing, pos())
        push(back, R29, landing)
        tried.add(behavior)
        save_case("One-way ledge " + hex(behavior))
assert tried == {0x38, 0x39, 0x3B}
assert sha(a.save) == origin and sha(root / "pokeemerald.gba") == a.rom_sha256
