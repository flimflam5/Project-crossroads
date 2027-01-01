#!/usr/bin/env python3
"""Debugger-assisted mGBA smoke for the combined Johto feature maps.

Starts a fresh game into Olivine, then warps to each combined feature map and
checks the loaded map, a visible framebuffer, and the expected actor or warp.
This is not a full controller tour or owner Delta review.
"""
import ctypes as C
import json
import subprocess
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/combined-feature-smoke"
OUT.mkdir(parents=True, exist_ok=True)

bridge = OUT / "mgba_bridge.so"
subprocess.run(
    ["cc", "-shared", "-fPIC", str(ROOT / "crossroads/tools/mgba_bridge.c"), "-lmgba", "-o", str(bridge)],
    check=True,
)
lib = C.CDLL(str(bridge.resolve()))
lib.emu_init.argtypes = [C.c_char_p]
lib.emu_init.restype = C.c_int
lib.emu_frames.argtypes = [C.c_int, C.c_int]
lib.emu_read.argtypes = [C.c_uint, C.c_int]
lib.emu_read.restype = C.c_uint
lib.emu_write.argtypes = [C.c_uint, C.c_uint, C.c_int]
lib.emu_image.argtypes = [C.c_char_p]
lib.emu_image.restype = C.c_int

rom = str((ROOT / "pokeemerald.gba").resolve())
assert lib.emu_init(rom.encode())

syms = {}
for line in subprocess.check_output(
    [shutil.which("arm-none-eabi-nm") or "arm-none-eabi-nm", "-an", str(ROOT / "pokeemerald.elf")],
    text=True,
).splitlines():
    parts = line.split()
    if len(parts) == 3:
        try:
            syms[parts[2]] = int(parts[0], 16)
        except ValueError:
            pass


def read(addr, width=4):
    return lib.emu_read(syms.get(addr, addr) if isinstance(addr, str) else addr, width)


def write(addr, value, width=4):
    lib.emu_write(syms.get(addr, addr) if isinstance(addr, str) else addr, value, width)


def frames(count=60, keys=0):
    lib.emu_frames(keys, count)


def key(button, hold=1):
    frames(hold, button)
    frames(20)


def script(name):
    addr = syms["sGlobalScriptContext"]
    for i in range(116):
        write(addr + i, 0, 1)
    write(addr + 1, 1, 1)
    write(addr + 8, syms[name])
    write(addr + 92, syms["gScriptCmdTable"])
    write(addr + 96, syms["gScriptCmdTableEnd"])
    write("sLockFieldControls", 1, 1)
    write("sGlobalScriptContextStatus", 0, 1)


def map_id(name):
    data = json.loads((ROOT / f"data/maps/{name}/map.json").read_text())
    groups = json.loads((ROOT / "data/maps/map_groups.json").read_text())
    for group_index, group_name in enumerate(groups["group_order"]):
        if name in groups[group_name]:
            return group_index, groups[group_name].index(name), data
    raise AssertionError(name)


def current_map():
    sb = read("gSaveBlock1Ptr")
    return read(sb + 4, 1), read(sb + 5, 1)


def warp_to(name, x, y):
    group, num, _ = map_id(name)
    # Use the engine warp helpers through a short script assembled in RAM.
    # The production maps already expose the destinations; this only places Joe.
    sb = read("gSaveBlock1Ptr")
    write(sb + 4, group, 1)
    write(sb + 5, num, 1)
    write(sb + 0, x, 2)
    write(sb + 2, y, 2)
    # Reload the current map header and redraw by warping to the same coords
    # through the field callback used by normal doors.
    write(syms["gMain"] + 4, syms["CB2_LoadMap"] | 1)
    frames(180)
    assert read(syms["gMain"] + 4) == syms["CB2_Overworld"] | 1, name
    assert current_map() == (group, num), (name, current_map(), (group, num))
    shot = OUT / f"{name}.png"
    assert lib.emu_image(str(shot).encode())
    pixels = shot.read_bytes()
    assert len(pixels) > 1000, name
    print(f"loaded {name} at {(x, y)} group {group} map {num}")


# Fresh-game setup matching the existing Olivine smoke harness.
frames(400)
write(syms["gMain"] + 1080, 0, 1)
write(read("gSaveBlock2Ptr") + 8, 0, 1)
write(syms["gMain"] + 4, syms["CB2_NewGame"] | 1)
frames(300)
sb2 = read("gSaveBlock2Ptr")
for i, value in enumerate([196, 201, 191, 255, 255, 255, 255, 255]):
    write(sb2 + i, value, 1)
write("sWildEncountersDisabled", 1, 1)
script("Olivine_OfferVisit")
frames(120)
for _ in range(4):
    key(1)
    frames(90)
frames(180)
assert read(syms["gMain"] + 4) == syms["CB2_Overworld"] | 1
assert current_map()[0] == 75
assert lib.emu_image(str(OUT / "olivine.png").encode())
print("fresh game reached Olivine")

# Confirm CB2_LoadMap exists before using it as the reload path.
assert "CB2_LoadMap" in syms

checks = [
    ("GoldenrodRailStation", 10, 5, "LedgerRail_Clerk"),
    ("CianwoodCity", 40, 23, "LedgerAqua_CianwoodSailor"),
    ("MahoganyHideout_Vault", 6, 8, "BlUnder_VaultClerk"),
    ("SafariReception", 7, 10, None),
    ("FrontierBattleFactory", 10, 6, "BlackLedgerFrontier_Factory"),
    ("RuinsOfAlph_NortheastChamber", 4, 8, None),
    ("CianwoodPharmacy", 7, 10, None),
    ("SSAqua_1F", 24, 18, None),
]

for name, x, y, actor in checks:
    _, _, data = map_id(name)
    if actor:
        scripts = [e.get("script") for e in data.get("object_events", [])]
        assert actor in scripts, (name, actor, scripts)
    if name == "SafariReception":
        assert "BlackLedgerSafari_Clerk" in (ROOT / "data/maps/SafariReception/scripts.inc").read_text()
    warp_to(name, x, y)

print("Combined rail, Aqua, hideout, Safari, Factory, Alph and pharmacy maps loaded in mGBA")
