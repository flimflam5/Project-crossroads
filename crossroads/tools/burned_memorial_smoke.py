#!/usr/bin/env python3
"""Reach the Burned Tower memorial and inspect it through normal controls."""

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
    parser.add_argument("--save", type=Path, required=True, help="Older battery near Ecruteak")
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    assert digest(root / "pokeemerald.gba") == args.sha256
    input_hash = digest(args.save)
    output = args.output.resolve()
    output.mkdir(parents=True)
    backup = output / "copy.sav"
    shutil.copyfile(args.save, backup)

    walker = root / "crossroads/tools/johto_network_smoke.py"
    source = walker.read_text()
    boundary = "plans=json.loads("
    assert source.count(boundary) == 1
    sys.argv = [str(walker), "--save", str(backup), "--library", str(args.library),
                "--output", str(output / "runtime")]
    game = {"__file__": str(walker), "__name__": "__main__"}
    exec(compile(source.split(boundary)[0], str(walker), "exec"), game)
    frames, lib, walk, pos, current, warp, go, read = (
        game[name] for name in ("frames", "lib", "walk", "pos", "current", "warp", "go", "read")
    )

    cellar, tower = "EcruteakCity_BurnedTower_B1F", "EcruteakCity_BurnedTower"
    go(cellar)
    clip_frames = output / "movement"
    clip_frames.mkdir()
    index = 0

    def record(n, pressed=0):
        nonlocal index
        for offset in range(0, n, 6):
            frames(min(6, n - offset), pressed)
            assert lib.emu_image(bytes(clip_frames / f"{index:05d}.png"))
            index += 1

    walk((14, 13))
    record(16, 64)
    record(30)
    assert current() == cellar and pos() == (14, 12), "The old viewing square must remain walkable"
    record(30, 32)
    record(45)
    assert current() == cellar and pos() == (14, 12), "Joe crossed the ruined timber"
    record(1, 1)
    record(120)
    assert read("sLockFieldControls", 1), "Examining the timbers did not open the memorial"
    assert lib.emu_image(bytes(output / "memorial-on-ruined-timbers.png"))
    game["close"]()
    record(16, 128)
    record(30)
    assert current() == cellar and pos() == (14, 13), "Unable to walk away after the memorial"

    for index_to_tower in (0, 1):
        assert warp(index_to_tower)[1] == tower
        assert warp(2)[1] == cellar

    subprocess.run(
        ["ffmpeg", "-v", "error", "-framerate", "10", "-i", str(clip_frames / "%05d.png"),
         "-vf", "scale=480:320:flags=neighbor", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(output / "burned-tower-memorial.mp4")],
        check=True,
    )
    assert digest(args.save) == input_hash
    (output / "results.json").write_text(json.dumps(dict(
        rom_sha256=args.sha256, source_battery_unchanged=True,
        method="mGBA with old battery Continue and normal D-pad/A inputs",
        memorial_position=[13, 12], viewing_position=[14, 12], basement_stair_round_trips=2,
        existing_memorial_text_opened=True, walk_away=True, result="PASS",
    ), indent=2) + "\n")


if __name__ == "__main__":
    main()
