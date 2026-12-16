#!/usr/bin/env python3
"""Read all three Sprout Tower notices and bump their visible stands."""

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
    parser.add_argument("--save", type=Path, required=True, help="Older battery near Violet")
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
    frames, lib, walk, pos, current, go, read = (
        game[name] for name in ("frames", "lib", "walk", "pos", "current", "go", "read")
    )

    clip_frames = output / "movement"
    clip_frames.mkdir()
    index = 0

    def record(n, pressed=0):
        nonlocal index
        for offset in range(0, n, 6):
            frames(min(6, n - offset), pressed)
            assert lib.emu_image(bytes(clip_frames / f"{index:05d}.png"))
            index += 1

    checks = []
    for floor, approach, button, target_port in (
        (1, (17, 25), 16, None),
        (2, (14, 28), 128, 1),
        (3, (18, 25), 16, None),
    ):
        room = f"SproutTower_{floor}F"
        go(room, target_port)
        walk(approach)
        record(30, button)
        record(30)
        assert (current(), pos()) == (room, approach), (room, 'traversed notice stand', pos())
        record(1, 1)
        record(180)
        assert read("sLockFieldControls", 1), (room, 'notice did not open')
        assert lib.emu_image(bytes(output / f"{room}-visible-notice.png"))
        game["close"]()
        checks.append(dict(floor=floor, approach=approach, bump_stopped=True, read_and_closed=True))
        print(room, "visible notice and collision PASS", flush=True)

    go("VioletCity")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-framerate", "10", "-i", str(clip_frames / "%05d.png"),
         "-vf", "scale=480:320:flags=neighbor", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         str(output / "sprout-tower-notices.mp4")],
        check=True,
    )
    assert digest(args.save) == input_hash
    (output / "results.json").write_text(json.dumps(dict(
        rom_sha256=args.sha256, source_battery_unchanged=True, method="mGBA with old battery Continue and normal D-pad/A inputs",
        floors=checks, returned_to_violet=True, result="PASS",
    ), indent=2) + "\n")


if __name__ == "__main__":
    main()
