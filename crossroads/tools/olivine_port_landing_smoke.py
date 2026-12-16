#!/usr/bin/env python3
"""Visit both Olivine north port leaves and inspect actual emulator frames."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from player_sprite_visibility import visible_pixels

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
parser.add_argument("--save", type=Path, required=True)
parser.add_argument("--library", required=True)
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--rom-sha256", required=True)
args = parser.parse_args()

root = args.root.resolve()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
trial = out / "private-test-copy.sav"
assert args.save.resolve() != trial
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(root / "pokeemerald.gba") == args.rom_sha256
input_sha = digest(args.save)
shutil.copyfile(args.save, trial)

driver = root / "crossroads/tools/johto_network_smoke.py"
sys.path.insert(0, str(driver.parent))
sys.argv = [
    driver.name, "--save", str(trial), "--library", args.library,
    "--output", str(out / "runner"), "--targets", "",
]
# Load the runtime helpers without running the unrelated regional tour.
source = driver.read_text()
marker = "plans=json.loads("
assert source.count(marker) == 1
game = {"__file__": str(driver), "__name__": "__main__"}
exec(compile(source.split(marker)[0], str(driver), "exec"), game)
game["dry_only"] = True
walk, current, pos, frames, lib, read, syms = [
    game[k] for k in ("walk", "current", "pos", "frames", "lib", "read", "syms")
]
key = game["key"]
city, terminal = "OlivineCity", "OlivineCity_PortTerminal"
capture_dir = out / "frames"
capture_dir.mkdir(exist_ok=True)
sequence = 0
records = []

def picture(path):
    assert lib.emu_image(str(path).encode())
    return path

def press(button, destination, target):
    global sequence
    delay = 120 if destination != current() else 32
    for duration, keys in ((16, button), (delay, 0)):
        for _ in range(duration // 4):
            frames(4, keys)
            picture(capture_dir / f"{sequence:04d}.png")
            sequence += 1
    assert (current(), pos()) == (destination, target), (
        "Unexpected port arrival", button, current(), pos(), destination, target
    )

def check_view(label, facing=None):
    path = picture(out / f"{label}.png")
    visible, total = visible_pixels(path, syms, read)
    assert visible == total, ("Player pixels hidden", label, visible, total)
    object_id = read(syms["gPlayerAvatar"] + 5, 1)
    actual_facing = read(syms["gObjectEvents"] + object_id * 36 + 24, 1) & 15
    if facing is not None:
        assert actual_facing == facing, ("Unexpected port facing", label, actual_facing)
    records.append(dict(case=label, map=current(), position=pos(), facing=actual_facing,
                        player_pixels_visible=visible, player_pixels_expected=total))

def cold_continue_landing():
    position = pos()
    party = read("gPlayerPartyPtr")
    count = read(read("gPlayerPartyCountPtr"), 1)
    original_party = bytes(read(party + i, 1) for i in range(count * 100))
    key(8)
    frames(90)
    for _ in range(12):
        cursor = read("sStartMenuCursorPos", 1)
        if read(syms["sCurrentStartMenuActions"] + cursor, 1) == 5:
            break
        key(128)
    else:
        raise AssertionError("Native Save menu unavailable")
    key(1)
    for _ in range(8):
        frames(180)
        key(1)
    for _ in range(3):
        frames(120)
        key(2)
    saved = out / "private-landing.sav"
    assert lib.emu_save(str(saved).encode(), 0)
    assert lib.emu_init(str(root / "pokeemerald.gba").encode())
    assert lib.emu_save(str(saved).encode(), 1)
    frames(4500)
    key(8)
    frames(180)
    key(1)
    frames(300)
    assert read(syms["gMain"] + 4) == syms["CB2_Overworld"] | 1
    assert current() == city and pos() == position
    party = read("gPlayerPartyPtr")
    assert count == read(read("gPlayerPartyCountPtr"), 1)
    assert bytes(read(party + i, 1) for i in range(count * 100)) == original_party
    check_view("landing-after-save-cold-continue")

assert current() == city, "Use a normally saved Olivine City test battery"
walk((23, 50))
for x, interior in ((23, 7), (24, 8)):
    if x == 24:
        press(16, city, (24, 50))
    check_view(f"{x}-pier")
    press(128, city, (x, 51))
    check_view(f"{x}-approach")
    press(128, terminal, (interior, 2))
    check_view(f"{x}-interior")
    press(128, terminal, (interior, 3))
    press(64, city, (x, 52))
    check_view(f"{x}-arrival", facing=2)
    press(64, city, (x, 51))
    check_view(f"{x}-walk-off")
    if x == 24:
        cold_continue_landing()
    press(64, city, (x, 50))
walk((24, 45))
check_view("promenade-after-return")
assert digest(args.save) == input_sha
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", "-framerate", "15",
    "-i", str(capture_dir / "%04d.png"), "-vf", "scale=480:320:flags=neighbor",
    "-pix_fmt", "yuv420p", str(out / "port-round-trip.mp4"),
], check=True)
report = dict(
    source_revision=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
    rom_sha256=args.rom_sha256, source_battery_sha256=input_sha,
    source_battery_unchanged=True,
    fixture="Read-only copy of a normally saved battery. Real walking and warps. Wild encounters disabled in test RAM.",
    records=records,
)
(out / "results.json").write_text(json.dumps(report, indent=2) + "\n")
print("Both north port leaves, player visibility, exact arrivals and walk-away passed.")
