#!/usr/bin/env python3
"""Append Johto rail clerks and the Cianwood Aqua sailor without shifting IDs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2]
SCRIPT = "crossroads/scripts/johto_transport.inc"
INCLUDE = '\t.include "crossroads/scripts/johto_transport.inc"\n'

# Pokemon Center clerks keep city exteriors and accepted actor lists intact
# except for one appended public contact. Goldenrod boards at the existing station.
CENTER_CLERKS = {
    "NewBarkTown_PokemonCenter_1F": (11, 4),
    "CherrygroveCity_PokemonCenter_1F": (12, 5),
    "VioletCity_PokemonCenter_1F": (12, 5),
    "AzaleaTown_PokemonCenter_1F": (11, 4),
    "GoldenrodCity_PokemonCenter_1F": (11, 4),
    "EcruteakCity_PokemonCenter_1F": (12, 5),
    "OlivineCity_PokemonCenter_1F": (12, 5),
    "CianwoodCity_PokemonCenter_1F": (11, 4),
    "MahoganyTown_PokemonCenter_1F": (12, 4),
    "BlackthornCity_PokemonCenter_1F": (11, 4),
}
CIANWOOD_SAILOR = ("CianwoodCity", 40, 22, "LedgerAqua_CianwoodSailor", "SAILOR")
STATION = "GoldenrodRailStation"
STATION_SCRIPT = "LedgerRail_Clerk"


def load(path):
    return json.loads((R / path).read_text())


def dump(path, value):
    return json.dumps(value, indent=2) + "\n"


def actor(x, y, script, gfx="MAN_1"):
    return dict(
        graphics_id="OBJ_EVENT_GFX_" + gfx,
        x=x,
        y=y,
        elevation=3,
        movement_type="MOVEMENT_TYPE_FACE_DOWN",
        movement_range_x=0,
        movement_range_y=0,
        trainer_type="TRAINER_TYPE_NONE",
        trainer_sight_or_berry_tree_id="0",
        script=script,
        flag="0",
    )


def ensure_clerk(header, x, y, script, gfx="MAN_1"):
    existing = [e for e in header["object_events"] if e["script"] == script]
    wanted = actor(x, y, script, gfx)
    if existing:
        assert existing[0]["x"] == x and existing[0]["y"] == y, (header["name"], existing[0])
        return False
    occupied = {(e["x"], e["y"]) for e in header["object_events"] + header["warp_events"] + header["bg_events"]}
    assert (x, y) not in occupied, (header["name"], x, y, "occupied clerk tile")
    header["object_events"].append(wanted)
    return True


def apply_header(header):
    name = header.get("name")
    if name in CENTER_CLERKS:
        x, y = CENTER_CLERKS[name]
        ensure_clerk(header, x, y, STATION_SCRIPT)
    if name == CIANWOOD_SAILOR[0]:
        ensure_clerk(header, CIANWOOD_SAILOR[1], CIANWOOD_SAILOR[2], CIANWOOD_SAILOR[3], CIANWOOD_SAILOR[4])
    if name == STATION and header.get("object_events"):
        header["object_events"][0]["script"] = STATION_SCRIPT
    return header


def generate(check=False):
    writes = {}
    for name, (x, y) in CENTER_CLERKS.items():
        path = f"data/maps/{name}/map.json"
        header = load(path)
        ensure_clerk(header, x, y, STATION_SCRIPT)
        writes[path] = dump(path, header)

    city_name, x, y, script, gfx = CIANWOOD_SAILOR
    city_path = f"data/maps/{city_name}/map.json"
    city = load(city_path)
    ensure_clerk(city, x, y, script, gfx)
    writes[city_path] = dump(city_path, city)

    station = load(f"data/maps/{STATION}/map.json")
    assert station["object_events"][0]["script"] in ("Goldenrod_StationClerk", STATION_SCRIPT)
    station["object_events"][0]["script"] = STATION_SCRIPT
    writes[f"data/maps/{STATION}/map.json"] = dump(f"data/maps/{STATION}/map.json", station)

    linked = (R / "data/event_scripts.s").read_text()
    if INCLUDE not in linked:
        linked += INCLUDE
    writes["data/event_scripts.s"] = linked

    script_text = (R / SCRIPT).read_text()
    writes[SCRIPT] = script_text

    if check:
        for path, body in writes.items():
            current = (R / path).read_text()
            assert current == body, ("Regenerate transport", path)
    else:
        for path, body in writes.items():
            target = R / path
            if not target.exists() or target.read_text() != body:
                target.write_text(body)
    print("Johto transport: rail clerks, Goldenrod station boarding and Cianwood Aqua sailor installed")
    return writes


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    generate(parser.parse_args().check)
