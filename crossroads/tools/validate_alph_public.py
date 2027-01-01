"""Verify Ruins thresholds, actors, safe paths and legacy map metadata independently."""

import json
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "d81015f58a63bf777e89c2b05f7a671e92be8a20"
NAME = "RuinsOfAlph"
MAP_FILE = "data/maps/RuinsOfAlph/map.json"
FOLDER = "data/layouts/HgssRuinsAlphWorld"
ATTRIBUTES = "data/tilesets/primary/alph_public_hgss/metatile_attributes.bin"
WORLD = "LAYOUT_HGSS_RUINS_ALPH_WORLD"
COORDS = [
    (20, 10),
    (20, 53),
    (14, 28),
    (31, 36),
    (31, 37),
    (31, 38),
    (25, 29),
    (14, 5),
    (15, 5),
    (15, 28),
    (9, 53),
    (9, 33),
]


def read_words(path):
    raw = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(raw) // 2}H", raw)


def previous_header():
    return json.loads(
        subprocess.check_output(["git", "show", BASE + ":" + MAP_FILE], cwd=ROOT)
    )


def validate(header):
    old = previous_header()
    expected = [dict(e, x=x, y=y) for e, (x, y) in zip(old["warp_events"], COORDS)]
    for x, y in COORDS[7:9]:
        expected.append(
            dict(
                x=x,
                y=y,
                elevation=0,
                dest_map="MAP_JOHTO_ROUTE36_ALPH_GATE",
                dest_warp_id="1",
            )
        )
    expected.append(dict(expected[2], x=15))
    expected[0].update(dest_map="MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER", dest_warp_id="0")
    expected[1].update(dest_map="MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER", dest_warp_id="0")
    expected.append(dict(x=9, y=53, elevation=0, dest_map="MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER", dest_warp_id="0"))
    expected.append(dict(x=9, y=33, elevation=0, dest_map="MAP_RUINS_OF_ALPH_NORTHWEST_CHAMBER", dest_warp_id="0"))
    assert header["layout"] == WORLD and header["warp_events"] == expected
    assert not header["connections"]
    assert len(old["object_events"]) == 1
    assert header["object_events"] == [dict(old["object_events"][0], x=19, y=28)]
    signs = [
        (13, 10, "Welcome"),
        (13, 30, "Hall"),
        (24, 31, "Center"),
        (27, 36, "Explore"),
    ]
    assert header["bg_events"] == [
        dict(
            type="sign",
            x=x,
            y=y,
            elevation=0,
            player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
            script="RuinsOfAlph_Sign" + name,
        )
        for x, y, name in signs
    ]
    fixed = {"layout", "warp_events", "connections", "object_events", "bg_events"}
    assert {k: v for k, v in old.items() if k not in fixed} == {
        k: v for k, v in header.items() if k not in fixed
    }
    rows = read_words(FOLDER + "/map.bin")
    mask = (ROOT / (FOLDER + "/continue.bin")).read_bytes()
    attrs = read_words(ATTRIBUTES)
    assert len(mask) == len(rows) == 40 * 64 and len(attrs) <= 512
    for index, entry in enumerate(header["warp_events"]):
        x, y = entry["x"], entry["y"]
        raw = rows[40 * y + x]
        assert not raw & 0xC00 and raw >> 12 == 3
        assert (
            attrs[raw & 1023] & 255
            == [0x60, 0x60, 0x60, 0x62, 0x62, 0x62, 0x60, 0x64, 0x64, 0x60, 0x60, 0x60][index]
        )
        dx, dy = (-1, 0) if 3 <= index <= 5 else (0, 1)
        assert not rows[40 * (y + dy) + x + dx] & 0xC00 and not mask[40 * y + x]
    for x, y, _ in signs:
        assert rows[40 * y + x] & 0xC00 and not mask[40 * y + x]
    source = json.loads(
        (
            ROOT / "crossroads/hgss/canonical_events/ruins-public-geometry.json"
        ).read_text()
    )
    grid = sum([c["permissions"] for c in source["cells"]], [])
    for i, ds in enumerate(grid):
        x, y = i % 32, i // 32
        gba = rows[y * 40 + x]
        if (x, y) not in COORDS and (x, y) not in [(x, y) for x, y, _ in signs]:
            assert bool(ds & 0x8000) == bool(gba & 0xC00), (x, y, hex(ds), hex(gba))
        if ds == 0x10:
            assert (gba >> 12, attrs[gba & 1023] & 255, mask[y * 40 + x]) == (
                1,
                0x15,
                2,
            )
    assert {mask[3 * 40], mask[6 * 40 + 15], mask[53 * 40 + 3], mask[42 * 40 + 24]} >= {
        0,
        5,
    }
    return old


if __name__ == "__main__":
    validate(json.loads((ROOT / MAP_FILE).read_text()))
    print(
        "Live Ruins exterior matches 2,048 HGSS permissions, ten doorway leaves, four signs and save safety."
    )
