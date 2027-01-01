#!/usr/bin/env python3
"""Static checks for the four outdoor Ruins of Alph chambers and gated rooms."""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


def words(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


outside = load("data/maps/RuinsOfAlph/map.json")
warps = {(e["x"], e["y"]): e for e in outside["warp_events"]}
assert warps[20, 10]["dest_map"] == "MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER"
assert warps[20, 53]["dest_map"] == "MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER"
assert warps[9, 53]["dest_map"] == "MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER"
assert warps[9, 33]["dest_map"] == "MAP_RUINS_OF_ALPH_NORTHWEST_CHAMBER"
assert warps[20, 10]["dest_map"] != "MAP_ALPH_CHAMBERS_1_F"
assert warps[20, 53]["dest_map"] != "MAP_ALPH_CHAMBERS_3_F"

attrs = words("data/tilesets/primary/alph_public_hgss/metatile_attributes.bin")
rows = words("data/layouts/HgssRuinsAlphWorld/map.bin")
for x, y in ((9, 33), (9, 53), (20, 10), (20, 53)):
    raw = rows[y * 40 + x]
    assert not raw & 0xC00 and attrs[raw & 1023] & 0xFF == 0x60, (x, y, hex(raw))

groups = load("data/maps/map_groups.json")
districts = groups["gMapGroup_CrossroadsJohtoDistricts"]
assert districts[-6:] == [
    "RuinsOfAlph_NortheastChamber",
    "RuinsOfAlph_SoutheastChamber",
    "RuinsOfAlph_NortheastSecondRoom",
    "RuinsOfAlph_SoutheastSecondRoom",
    "RuinsOfAlph_NortheastHiddenRoom",
    "RuinsOfAlph_SoutheastHiddenRoom",
]
assert len(groups["gMapGroup_CrossroadsJohtoExpansion"]) == 113

chambers = {
    "RuinsOfAlph_NortheastChamber": (0, "RuinsOfAlph_NortheastChamber_EscapeRopeUsed", "ESCAPE"),
    "RuinsOfAlph_SoutheastChamber": (2, "RuinsOfAlph_SoutheastChamber_FlashUsed", "FLASH"),
    "RuinsOfAlph_SouthwestChamber": (1, "RuinsOfAlph_SouthwestChamber_WaterStoneUsed", "WATER"),
    "RuinsOfAlph_NorthwestChamber": (3, "Crossroads_AlphHasNonEggHoOh", "HO-OH"),
}
for name, (puzzle, token, label) in chambers.items():
    header = load(f"data/maps/{name}/map.json")
    scripts = (ROOT / f"data/maps/{name}/scripts.inc").read_text()
    assert header["warp_events"][0]["dest_map"] == "MAP_DYNAMIC"
    assert "Crossroads_AlphSetChamberReturn" in scripts
    assert f"setvar VAR_0x8004, {puzzle}" in scripts
    assert "setvar VAR_0x8005, FALSE" in scripts
    assert token in scripts and label in scripts
    assert "giveitem" not in scripts and "setflag" not in scripts
    if name == "RuinsOfAlph_SoutheastChamber":
        assert "goto_if_unset FLAG_BADGE02_GET" in scripts
        assert "HIVE BADGE" in scripts
        flash = (ROOT / "src/crossroads_alph.c").read_text()
        assert "FlagGet(FLAG_BADGE02_GET)" in flash
        assert "FLAG_BADGE02_GET" in flash and "AlphFacingNorthWall(MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER)" in flash

for name, hall in (
    ("RuinsOfAlph_NortheastSecondRoom", (25, 6)),
    ("RuinsOfAlph_SoutheastSecondRoom", (25, 42)),
):
    scripts = (ROOT / f"data/maps/{name}/scripts.inc").read_text()
    assert "MAP_RUINS_OF_ALPH_" in scripts and "_HIDDEN_ROOM" in scripts

# Real mechanics stay in the field-use path; the old generic chambers remain
# registered for existing saves but are no longer the outdoor destinations.
assert "Crossroads_AlphShouldUseEscapeRope" in (ROOT / "src/item_use.c").read_text()
assert "Crossroads_AlphShouldUseFlash" in (ROOT / "src/fldeff_flash.c").read_text()
assert "AlphChambers_1F" in load("data/maps/map_groups.json")["gMapGroup_CrossroadsOlivine"]
print("Ruins of Alph outdoor chambers, real gate mechanics and append-only IDs: PASS")
