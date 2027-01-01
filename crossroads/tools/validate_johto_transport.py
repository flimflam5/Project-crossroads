#!/usr/bin/env python3
"""Independent checks for Johto rail clerks, Aqua sailings and hideout access."""
from __future__ import annotations

import json
import struct
from pathlib import Path

from build_johto_transport import CENTER_CLERKS, CIANWOOD_SAILOR, STATION, STATION_SCRIPT

R = Path(__file__).resolve().parents[2]
CITIES = (
    "NewBarkTown",
    "CherrygroveCity",
    "VioletCity",
    "AzaleaTown",
    "GoldenrodCity",
    "EcruteakCity",
    "OlivineCity",
    "CianwoodCity",
    "MahoganyTown",
    "BlackthornCity",
)
RAIL_WARPS = {
    "MAP_NEW_BARK_TOWN": (8, 33),
    "MAP_CHERRYGROVE_CITY": (52, 8),
    "MAP_VIOLET_CITY": (49, 56),
    "MAP_AZALEA_TOWN": (9, 14),
    "MAP_GOLDENROD_RAIL_STATION": (10, 13),
    "MAP_ECRUTEAK_CITY": (45, 56),
    "MAP_OLIVINE_CITY": (16, 34),
    "MAP_CIANWOOD_CITY": (9, 32),
    "MAP_MAHOGANY_TOWN": (34, 33),
    "MAP_BLACKTHORN_CITY": (9, 33),
}


def load(path):
    return json.loads((R / path).read_text())


def words(path):
    data = (R / path).read_bytes()
    return struct.unpack(f"<{len(data)//2}H", data)


def walkable(map_name, x, y):
    header = load(f"data/maps/{map_name}/map.json")
    layouts = {l["id"]: l for l in load("data/layouts/layouts.json")["layouts"]}
    layout = layouts[header["layout"]]
    cells = words(layout["blockdata_filepath"])
    tile = cells[y * layout["width"] + x]
    return (tile >> 10) & 3 == 0


def main():
    scripts = (R / "crossroads/scripts/johto_transport.inc").read_text()
    linked = (R / "data/event_scripts.s").read_text()
    assert 'crossroads/scripts/johto_transport.inc' in linked
    for dest, (x, y) in RAIL_WARPS.items():
        assert f"warp {dest}, {x}, {y}" in scripts, dest
    station = load(f"data/maps/{STATION}/map.json")
    assert station["object_events"][0]["script"] == STATION_SCRIPT
    assert walkable(STATION, 10, 13)

    for name, (x, y) in CENTER_CLERKS.items():
        header = load(f"data/maps/{name}/map.json")
        clerks = [e for e in header["object_events"] if e["script"] == STATION_SCRIPT]
        assert len(clerks) == 1 and (clerks[0]["x"], clerks[0]["y"]) == (x, y), name
        assert walkable(name, x, y), (name, x, y)
        assert all(e["trainer_type"] == "TRAINER_TYPE_NONE" for e in header["object_events"])

    city = load("data/maps/CianwoodCity/map.json")
    sailor = [e for e in city["object_events"] if e["script"] == CIANWOOD_SAILOR[3]]
    assert len(sailor) == 1 and (sailor[0]["x"], sailor[0]["y"]) == CIANWOOD_SAILOR[1:3]
    assert walkable("CianwoodCity", CIANWOOD_SAILOR[1], CIANWOOD_SAILOR[2])

    aqua = (R / "crossroads/scripts/ss_aqua.inc").read_text()
    assert "MAP_CIANWOOD_CITY, 40, 23" in aqua
    assert "Sail to CIANWOOD" in aqua
    assert walkable("CianwoodCity", 40, 23)
    port = (R / "crossroads/scripts/hgss_olivine_landmarks.inc").read_text()
    assert "captain can sail to CIANWOOD" in port
    quay = load("data/maps/OlivineCity_PortQuay/map.json")
    assert any(e["dest_map"] == "MAP_SS_AQUA_1F" for e in quay["warp_events"])

    hideout = [f"MahoganyHideout_B{i}F" for i in (1, 2, 3)] + ["MahoganyHideout_Vault"]
    maps = {n: load(f"data/maps/{n}/map.json") for n in hideout + ["MahoganyTown_SupplyOffice", "MahoganyTown"]}
    assert any(e["dest_map"] == "MAP_MAHOGANY_TOWN_SUPPLY_OFFICE" for e in maps["MahoganyTown"]["warp_events"])
    assert maps["MahoganyTown_SupplyOffice"]["warp_events"][1]["dest_map"] == "MAP_MAHOGANY_HIDEOUT_B1_F"
    assert any(e["dest_map"] == "MAP_MAHOGANY_HIDEOUT_VAULT" for e in maps["MahoganyHideout_B3F"]["warp_events"])
    vault = maps["MahoganyHideout_Vault"]
    assert vault["warp_events"][0]["dest_map"] == "MAP_MAHOGANY_HIDEOUT_B3_F"
    assert walkable("MahoganyHideout_Vault", vault["warp_events"][0]["x"], vault["warp_events"][0]["y"] - 1)
    print("Johto rail, Aqua sailings and Mahogany hideout contracts: PASS")


if __name__ == "__main__":
    main()
