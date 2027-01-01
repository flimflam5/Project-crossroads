#!/usr/bin/env python3
"""Wire the four HGSS Ruins of Alph outdoor chambers and their gated rooms.

Appends map/layout IDs only. Cave-pocket chambers keep their existing IDs.
Generic AlphChambers maps stay registered so old saves still resolve.
"""
import json
import shutil
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


def dump(path, value):
    (ROOT / path).write_text(json.dumps(value, indent=2) + "\n")


def words(path):
    data = (ROOT / path).read_bytes()
    return list(struct.unpack(f"<{len(data) // 2}H", data))


def pack(values):
    return struct.pack(f"<{len(values)}H", *values)


def copy_layout(src_name, dst_name, layout_id, layout_name):
    src = ROOT / f"data/layouts/{src_name}"
    dst = ROOT / f"data/layouts/{dst_name}"
    dst.mkdir(parents=True, exist_ok=True)
    for fn in ("map.bin", "border.bin"):
        shutil.copyfile(src / fn, dst / fn)
    layouts = load("data/layouts/layouts.json")
    if any(entry["id"] == layout_id for entry in layouts["layouts"]):
        return
    src_layout = next(entry for entry in layouts["layouts"] if entry["name"] == f"{src_name}_Layout")
    layouts["layouts"].append(
        dict(
            src_layout,
            id=layout_id,
            name=layout_name,
            border_filepath=f"data/layouts/{dst_name}/border.bin",
            blockdata_filepath=f"data/layouts/{dst_name}/map.bin",
        )
    )
    dump("data/layouts/layouts.json", layouts)


def chamber_map(name, map_id, layout, puzzle, gate_script, second_map):
    folder = ROOT / f"data/maps/{name}"
    folder.mkdir(parents=True, exist_ok=True)
    dump(
        f"data/maps/{name}/map.json",
        {
            "id": map_id,
            "name": name,
            "layout": layout,
            "music": "MUS_PETALBURG_WOODS",
            "region": "REGION_HOENN",
            "region_map_section": "MAPSEC_RUINS_OF_ALPH",
            "requires_flash": False,
            "weather": "WEATHER_NONE",
            "map_type": "MAP_TYPE_UNDERGROUND",
            "allow_cycling": False,
            "allow_escaping": False,
            "allow_running": True,
            "show_map_name": False,
            "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
            "connections": None,
            "object_events": [],
            "warp_events": [
                {"x": 4, "y": 9, "elevation": 0, "dest_map": "MAP_DYNAMIC", "dest_warp_id": "0"},
                {"x": 5, "y": 2, "elevation": 0, "dest_map": second_map, "dest_warp_id": "0"},
                {"x": 5, "y": 1, "elevation": 0, "dest_map": second_map, "dest_warp_id": "0"},
            ],
            "coord_events": [],
            "bg_events": [
                {
                    "type": "sign",
                    "x": 5,
                    "y": 4,
                    "elevation": 0,
                    "player_facing_dir": "BG_EVENT_PLAYER_FACING_ANY",
                    "script": f"{name}_Puzzle",
                },
                {
                    "type": "sign",
                    "x": 5,
                    "y": 1,
                    "elevation": 0,
                    "player_facing_dir": "BG_EVENT_PLAYER_FACING_NORTH",
                    "script": gate_script,
                },
            ],
        },
    )
    return puzzle


def write_chamber_scripts(name, puzzle, hall_x, hall_y, gate_kind):
    text = f"""{name}_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, {name}_OnTransition
    .byte 0
{name}_OnTransition::
    special Crossroads_AlphSetChamberReturn
    end
{name}_Puzzle::
    lockall
    fadescreen FADE_TO_BLACK
    setvar VAR_0x8004, {puzzle}
    setvar VAR_0x8005, FALSE
    special DoSlidingPuzzle
    goto_if_eq VAR_RESULT, TRUE, {name}_Puzzle_Success
    releaseall
    end
{name}_Puzzle_Success::
    warp MAP_RUINS_OF_ALPH_UNDERGROUND_HALL, {hall_x}, {hall_y}
    waitstate
    releaseall
    end

"""
    if gate_kind == "escape":
        text += f"""{name}_HiddenGate::
    msgbox {name}_HiddenGate_Text, MSGBOX_SIGN
    end
{name}_HiddenGate_Text:
    .string "ESCAPE$"
{name}_EscapeRopeUsed::
    lockall
    setmetatile 5, 1, 40, FALSE
    special DrawWholeMapView
    releaseall
    end
"""
    elif gate_kind == "flash":
        text += f"""{name}_HiddenGate::
    msgbox {name}_HiddenGate_Text, MSGBOX_SIGN
    end
{name}_HiddenGate_Text:
    .string "FLASH$"
{name}_FlashUsed::
    lockall
    setmetatile 5, 1, 40, FALSE
    special DrawWholeMapView
    releaseall
    end
"""
    (ROOT / f"data/maps/{name}/scripts.inc").write_text(text)


def write_second(name, map_id, layout, chamber, hidden, fall_x, fall_y):
    folder = ROOT / f"data/maps/{name}"
    folder.mkdir(parents=True, exist_ok=True)
    dump(
        f"data/maps/{name}/map.json",
        {
            "id": map_id,
            "name": name,
            "layout": layout,
            "music": "MUS_PETALBURG_WOODS",
            "region": "REGION_HOENN",
            "region_map_section": "MAPSEC_RUINS_OF_ALPH",
            "requires_flash": False,
            "weather": "WEATHER_NONE",
            "map_type": "MAP_TYPE_UNDERGROUND",
            "allow_cycling": False,
            "allow_escaping": False,
            "allow_running": True,
            "show_map_name": False,
            "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
            "connections": None,
            "object_events": [],
            "warp_events": [
                {"x": 6, "y": 17, "elevation": 0, "dest_map": chamber, "dest_warp_id": "1"}
            ],
            "coord_events": [
                {
                    "type": "trigger",
                    "x": 6,
                    "y": 3,
                    "elevation": 0,
                    "var": "VAR_TEMP_0",
                    "var_value": "0",
                    "script": f"{name}_Fall",
                }
            ],
            "bg_events": [],
        },
    )
    (ROOT / f"data/maps/{name}/scripts.inc").write_text(
        f"""{name}_MapScripts::
    .byte 0
{name}_Fall::
    lockall
    warp {hidden}, {fall_x}, {fall_y}
    waitstate
    releaseall
    end
"""
    )


def write_hidden(name, map_id, layout, hall_x, hall_y, fall_x, fall_y):
    folder = ROOT / f"data/maps/{name}"
    folder.mkdir(parents=True, exist_ok=True)
    dump(
        f"data/maps/{name}/map.json",
        {
            "id": map_id,
            "name": name,
            "layout": layout,
            "music": "MUS_PETALBURG_WOODS",
            "region": "REGION_HOENN",
            "region_map_section": "MAPSEC_RUINS_OF_ALPH",
            "requires_flash": False,
            "weather": "WEATHER_NONE",
            "map_type": "MAP_TYPE_UNDERGROUND",
            "allow_cycling": False,
            "allow_escaping": False,
            "allow_running": True,
            "show_map_name": False,
            "battle_scene": "MAP_BATTLE_SCENE_NORMAL",
            "connections": None,
            "object_events": [],
            "warp_events": [],
            "coord_events": [
                {
                    "type": "trigger",
                    "x": fall_x,
                    "y": fall_y,
                    "elevation": 0,
                    "var": "VAR_TEMP_0",
                    "var_value": "0",
                    "script": f"{name}_Fall",
                }
            ],
            "bg_events": [],
        },
    )
    (ROOT / f"data/maps/{name}/scripts.inc").write_text(
        f"""{name}_MapScripts::
    .byte 0
{name}_Fall::
    lockall
    warp MAP_RUINS_OF_ALPH_UNDERGROUND_HALL, {hall_x}, {hall_y}
    waitstate
    releaseall
    end
"""
    )


def patch_existing_chamber(name):
    path = f"data/maps/{name}/map.json"
    data = load(path)
    data["warp_events"][0]["dest_map"] = "MAP_DYNAMIC"
    data["warp_events"][0]["dest_warp_id"] = "0"
    dump(path, data)
    scripts = (ROOT / f"data/maps/{name}/scripts.inc").read_text()
    if "MAP_SCRIPT_ON_TRANSITION" not in scripts:
        scripts = scripts.replace(
            f"{name}_MapScripts::\n    .byte 0\n",
            f"{name}_MapScripts::\n    map_script MAP_SCRIPT_ON_TRANSITION, {name}_OnTransition\n    .byte 0\n{name}_OnTransition::\n    special Crossroads_AlphSetChamberReturn\n    end\n",
        )
        (ROOT / f"data/maps/{name}/scripts.inc").write_text(scripts)


def patch_outdoor():
    path = "data/maps/RuinsOfAlph/map.json"
    data = load(path)
    data["warp_events"][0]["dest_map"] = "MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER"
    data["warp_events"][0]["dest_warp_id"] = "0"
    data["warp_events"][1]["dest_map"] = "MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER"
    data["warp_events"][1]["dest_warp_id"] = "0"
    existing = {(e["x"], e["y"]) for e in data["warp_events"]}
    if (9, 53) not in existing:
        data["warp_events"].append(
            {
                "x": 9,
                "y": 53,
                "elevation": 0,
                "dest_map": "MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER",
                "dest_warp_id": "0",
            }
        )
    if (9, 33) not in existing:
        data["warp_events"].append(
            {
                "x": 9,
                "y": 33,
                "elevation": 0,
                "dest_map": "MAP_RUINS_OF_ALPH_NORTHWEST_CHAMBER",
                "dest_warp_id": "0",
            }
        )
    dump(path, data)

    # Give the two previously unwired west doors the same non-animated door
    # behavior as the north and south chamber leaves.
    attr_path = ROOT / "data/tilesets/primary/alph_public_hgss/metatile_attributes.bin"
    attrs = words(attr_path)
    attrs[73] = (attrs[73] & ~0xFF) | 0x60
    attr_path.write_bytes(pack(attrs))

    groups = load("data/maps/map_groups.json")
    # Expansion is already at the 113-map linear cap before the district group.
    # Append only; do not shift existing district or Safari IDs.
    districts = groups["gMapGroup_CrossroadsJohtoDistricts"]
    for name in (
        "RuinsOfAlph_NortheastChamber",
        "RuinsOfAlph_SoutheastChamber",
        "RuinsOfAlph_NortheastSecondRoom",
        "RuinsOfAlph_SoutheastSecondRoom",
        "RuinsOfAlph_NortheastHiddenRoom",
        "RuinsOfAlph_SoutheastHiddenRoom",
    ):
        if name not in districts:
            districts.append(name)
    dump("data/maps/map_groups.json", groups)

    includes = (ROOT / "data/event_scripts.s").read_text()
    block = """
	.include "data/maps/RuinsOfAlph_NortheastChamber/scripts.inc"

	.include "data/maps/RuinsOfAlph_SoutheastChamber/scripts.inc"

	.include "data/maps/RuinsOfAlph_NortheastSecondRoom/scripts.inc"

	.include "data/maps/RuinsOfAlph_SoutheastSecondRoom/scripts.inc"

	.include "data/maps/RuinsOfAlph_NortheastHiddenRoom/scripts.inc"

	.include "data/maps/RuinsOfAlph_SoutheastHiddenRoom/scripts.inc"
"""
    if "RuinsOfAlph_NortheastChamber/scripts.inc" not in includes:
        includes = includes.replace(
            '\t.include "data/maps/RuinsOfAlph_NorthwestHiddenRoom/scripts.inc"\n',
            '\t.include "data/maps/RuinsOfAlph_NorthwestHiddenRoom/scripts.inc"\n' + block,
        )
        (ROOT / "data/event_scripts.s").write_text(includes)


def main():
    copy_layout(
        "RuinsOfAlph_SouthwestChamber",
        "RuinsOfAlph_NortheastChamber",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_CHAMBER",
        "RuinsOfAlph_NortheastChamber_Layout",
    )
    copy_layout(
        "RuinsOfAlph_SouthwestChamber",
        "RuinsOfAlph_SoutheastChamber",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_CHAMBER",
        "RuinsOfAlph_SoutheastChamber_Layout",
    )
    copy_layout(
        "RuinsOfAlph_SouthwestSecondRoom",
        "RuinsOfAlph_NortheastSecondRoom",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_SECOND_ROOM",
        "RuinsOfAlph_NortheastSecondRoom_Layout",
    )
    copy_layout(
        "RuinsOfAlph_SouthwestSecondRoom",
        "RuinsOfAlph_SoutheastSecondRoom",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_SECOND_ROOM",
        "RuinsOfAlph_SoutheastSecondRoom_Layout",
    )
    copy_layout(
        "RuinsOfAlph_SouthwestHiddenRoom",
        "RuinsOfAlph_NortheastHiddenRoom",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_HIDDEN_ROOM",
        "RuinsOfAlph_NortheastHiddenRoom_Layout",
    )
    copy_layout(
        "RuinsOfAlph_SouthwestHiddenRoom",
        "RuinsOfAlph_SoutheastHiddenRoom",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_HIDDEN_ROOM",
        "RuinsOfAlph_SoutheastHiddenRoom_Layout",
    )

    chamber_map(
        "RuinsOfAlph_NortheastChamber",
        "MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_CHAMBER",
        0,
        "RuinsOfAlph_NortheastChamber_HiddenGate",
        "MAP_RUINS_OF_ALPH_NORTHEAST_SECOND_ROOM",
    )
    chamber_map(
        "RuinsOfAlph_SoutheastChamber",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_CHAMBER",
        2,
        "RuinsOfAlph_SoutheastChamber_HiddenGate",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_SECOND_ROOM",
    )
    write_chamber_scripts("RuinsOfAlph_NortheastChamber", 0, 25, 6, "escape")
    write_chamber_scripts("RuinsOfAlph_SoutheastChamber", 2, 25, 42, "flash")
    write_second(
        "RuinsOfAlph_NortheastSecondRoom",
        "MAP_RUINS_OF_ALPH_NORTHEAST_SECOND_ROOM",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_SECOND_ROOM",
        "MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER",
        "MAP_RUINS_OF_ALPH_NORTHEAST_HIDDEN_ROOM",
        11,
        7,
    )
    write_second(
        "RuinsOfAlph_SoutheastSecondRoom",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_SECOND_ROOM",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_SECOND_ROOM",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_HIDDEN_ROOM",
        11,
        7,
    )
    write_hidden(
        "RuinsOfAlph_NortheastHiddenRoom",
        "MAP_RUINS_OF_ALPH_NORTHEAST_HIDDEN_ROOM",
        "LAYOUT_RUINS_OF_ALPH_NORTHEAST_HIDDEN_ROOM",
        25,
        6,
        20,
        13,
    )
    write_hidden(
        "RuinsOfAlph_SoutheastHiddenRoom",
        "MAP_RUINS_OF_ALPH_SOUTHEAST_HIDDEN_ROOM",
        "LAYOUT_RUINS_OF_ALPH_SOUTHEAST_HIDDEN_ROOM",
        25,
        42,
        20,
        13,
    )
    patch_existing_chamber("RuinsOfAlph_SouthwestChamber")
    patch_existing_chamber("RuinsOfAlph_NorthwestChamber")
    patch_outdoor()
    print("Installed four outdoor Alph chambers, gated rooms and dynamic returns.")


if __name__ == "__main__":
    main()
