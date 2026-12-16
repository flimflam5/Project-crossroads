#!/usr/bin/env python3
"""Walk both directions through every Cherrygrove east road lane and compare native Joe pixels."""

import argparse
import hashlib
import json
import shutil
import sys
import subprocess
from pathlib import Path
from player_sprite_visibility import visible_pixels

ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
ap.add_argument("--save", type=Path, required=True)
ap.add_argument("--output", type=Path, required=True)
ap.add_argument("--rom-sha256", required=True)
ap.add_argument("--library", required=True)
ap.add_argument("--expect", choices=("occluded", "visible"), default="visible")
a = ap.parse_args()
root = a.root.resolve()
out = a.output.resolve()
out.mkdir(exist_ok=True, parents=True)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(root / "pokeemerald.gba") == a.rom_sha256
old = sha(a.save)
trial = out / "input-copy.sav"
assert a.save.resolve() != trial
shutil.copyfile(a.save, trial)
driver = root / "crossroads/tools/johto_network_smoke.py"
sys.path.insert(0, str(driver.parent))
sys.argv = [
    str(driver),
    "--save",
    str(trial),
    "--output",
    str(out / "runner"),
    "--library",
    a.library,
    "--targets",
    "",
]
source = driver.read_text()
marker = "plans=json.loads("
assert source.count(marker) == 1
d = {"__name__": "__main__", "__file__": str(driver)}
exec(compile(source.split(marker)[0], str(driver), "exec"), d)
d["dry_only"] = True
walk, cur, pos, frames, lib, read, syms = [
    d[k] for k in ("walk", "current", "pos", "frames", "lib", "read", "syms")
]
route, city = "JohtoRoute29", "CherrygroveCity"
assert cur() == route
results = []
motion = []
movie = out / "motion"
movie.mkdir(exist_ok=True)
count = 0


def move(k):
    global count
    for frame_count, button in ((16, k), (60, 0)):
        for _ in range(frame_count // 4):
            frames(4, button)
            native = movie / f"{count:04d}.png"
            assert lib.emu_image(str(native).encode())
            visible, expected = visible_pixels(native, syms, read)
            motion.append(
                dict(
                    frame=count,
                    map=cur(),
                    position=pos(),
                    visible=visible,
                    expected=expected,
                )
            )
            count += 1


def sample(map_, x, y, direction):
    assert (cur(), pos()) == (map_, (x, y)), (map_, (x, y), cur(), pos())
    frames(40)
    p = out / f"{map_}-{x}-{y}-{direction}.png"
    assert lib.emu_image(str(p).encode())
    visible, expected = visible_pixels(p, syms, read)
    results.append(
        dict(
            map=map_,
            position=[x, y],
            direction=direction,
            visible=visible,
            expected=expected,
            png=p.name,
        )
    )


for y in (14, 15, 16, 17):
    walk((1, y))
    sample(route, 1, y, "west")
    move(32)
    sample(route, 0, y, "west")
    move(32)
    sample(city, 63, y, "west")
    move(32)
    sample(city, 62, y, "west")
    move(16)
    sample(city, 63, y, "east")
    move(16)
    sample(route, 0, y, "east")
    move(16)
    sample(route, 1, y, "east")
subprocess.run(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        "15",
        "-i",
        str(movie / "%04d.png"),
        "-pix_fmt",
        "yuv420p",
        str(out / "four-lane-seam.mp4"),
    ],
    check=True,
)
defect = any(r["visible"] != r["expected"] for r in results + motion)
(out / "results.json").write_text(
    json.dumps(
        dict(
            rom_sha256=a.rom_sha256,
            expected=a.expect,
            cases=results,
            motion=motion,
            original_battery_unchanged=old == sha(a.save),
            method="Native normal movement, suppressed wild encounters in process RAM. Opaque Joe sprite rendered pixels compared against the actual framebuffer.",
        ),
        indent=2,
    )
    + "\n"
)
assert old == sha(a.save) and sha(root / "pokeemerald.gba") == a.rom_sha256
assert defect == (a.expect == "occluded"), (
    a.expect,
    [r for r in results + motion if r["visible"] != r["expected"]],
)
print(
    "Native road seam check PASS",
    a.expect,
    sum(r["visible"] != r["expected"] for r in results + motion),
    "occluded frames",
)
