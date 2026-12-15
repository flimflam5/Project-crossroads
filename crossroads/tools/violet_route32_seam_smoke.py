#!/usr/bin/env python3
"""Cross each visible Violet–Route 32 lane independently on a pinned ROM."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, required=True, help="Old battery saved near Route 36's Violet gate")
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    rom = root / "pokeemerald.gba"
    assert digest(rom) == args.sha256
    original_save = digest(args.save)
    output = args.output.resolve()
    output.mkdir(parents=True)
    copy = output / "copy.sav"
    shutil.copyfile(args.save, copy)

    walker = root / "crossroads/tools/johto_network_smoke.py"
    source = walker.read_text()
    boundary = "plans=json.loads("
    assert source.count(boundary) == 1
    sys.argv = [str(walker), "--save", str(copy), "--library", str(args.library),
                "--output", str(output / "runtime")]
    game = {"__file__": str(walker), "__name__": "__main__"}
    exec(compile(source.split(boundary)[0], str(walker), "exec"), game)
    frames, lib, walk, pos, current, warp = (
        game[name] for name in ("frames", "lib", "walk", "pos", "current", "warp")
    )

    city, route = "VioletCity", "JohtoRoute32"
    if current() == "JohtoRoute36":
        for destination in ("VioletCity_WestGate", city):
            index = next(
                i for i, event in enumerate(game["maps"][current()]["warp_events"])
                if game["ids"][event["dest_map"]] == destination
            )
            warp(index)
            assert current() == destination
    assert current() == city

    clip_frames = output / "movement"
    clip_frames.mkdir()
    index = 0

    def record(n, pressed=0):
        nonlocal index
        for offset in range(0, n, 6):
            frames(min(6, n - offset), pressed)
            assert lib.emu_image(bytes(clip_frames / f"{index:05d}.png"))
            index += 1

    def step(direction, expectation):
        record(16, direction)
        record(30)
        actual = (current(), pos())
        assert actual == expectation, (direction, expectation, actual)

    lanes = []
    for x in (22, 23, 24):
        route_x = x - 9
        walk((x, 70))
        step(128, (city, (x, 71)))
        step(128, (route, (route_x, 0)))
        assert lib.emu_image(bytes(output / f"lane-{x}-Route32.png"))
        step(128, (route, (route_x, 1)))
        step(64, (route, (route_x, 0)))
        step(64, (city, (x, 71)))
        assert lib.emu_image(bytes(output / f"lane-{x}-Violet.png"))
        step(64, (city, (x, 70)))
        lanes.append(dict(violet_x=x, route_x=route_x, both_directions=True, walk_away=True))

    clip = output / "violet-route32-three-lanes.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-framerate", "10", "-i", str(clip_frames / "%05d.png"),
         "-vf", "scale=480:320:flags=neighbor", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(clip)],
        check=True,
    )
    assert digest(args.save) == original_save
    (output / "results.json").write_text(json.dumps(dict(
        rom_sha256=args.sha256, source_battery_unchanged=True,
        method="mGBA normal D-pad and old battery Continue", lanes=lanes, result="PASS",
    ), indent=2) + "\n")
    print("Violet / Route 32 controller playtest PASS, all three lanes both ways and walk-away")


if __name__ == "__main__":
    main()
