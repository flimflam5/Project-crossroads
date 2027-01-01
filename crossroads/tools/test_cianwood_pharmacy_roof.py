#!/usr/bin/env python3
"""Cianwood Pharmacy roof must use its private slate-blue bank, not grass green."""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def words(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


def palette(path):
    colors = []
    for line in (ROOT / path).read_text().splitlines()[3:]:
        if line.strip():
            colors.append(tuple(map(int, line.split()[:3])))
    return colors


pal = palette("data/tilesets/secondary/bl_gym_cianwood/palettes/12.pal")
# Roof ribs and fill. Blue must lead green; the old bank was grass-green.
for index in (1, 5, 6, 7, 8):
    r, g, b = pal[index]
    assert b > g and b > r, (index, pal[index])

layouts = {entry["id"]: entry for entry in json.loads((ROOT / "data/layouts/layouts.json").read_text())["layouts"]}
header = json.loads((ROOT / "data/maps/CianwoodCity/map.json").read_text())
layout = layouts[header["layout"]]
assert layout["secondary_tileset"] == "gTileset_BlGymCianwoodSecondary"
grid = words(layout["blockdata_filepath"])
width = layout["width"]
secondary = words("data/tilesets/secondary/bl_gym_cianwood/metatiles.bin")
primary = words("data/tilesets/primary/bl_gym_cianwood/metatiles.bin")

pharmacy = []
for y in range(30, 34):
    for x in range(17, 21):
        pharmacy.append(grid[y * width + x] & 1023)
assert pharmacy == list(range(0x3E0, 0x3F0))

bank12 = []
for y in range(layout["height"]):
    for x in range(width):
        mid = grid[y * width + x] & 1023
        meta = primary[mid * 8 : mid * 8 + 8] if mid < 512 else secondary[(mid - 512) * 8 : (mid - 512) * 8 + 8]
        if any((tile >> 12) == 12 and (tile & 1023) for tile in meta):
            bank12.append((x, y, mid))
assert {(x, y) for x, y, _ in bank12} == {(x, y) for y in range(30, 34) for x in range(17, 21)}
for _, _, mid in bank12:
    meta = secondary[(mid - 512) * 8 : (mid - 512) * 8 + 8]
    assert any((tile >> 12) == 12 for tile in meta[4:]), hex(mid)

print("Cianwood Pharmacy roof uses private slate-blue palette bank 12: PASS")
