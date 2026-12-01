"""HGSS Route 32–Ruins of Alph gatehouse (matrix 0070)."""
from build_hgss_route32_center import visitor, warp

GATE = "JohtoRoute32_AlphGate"
GATE_ID = "MAP_JOHTO_ROUTE32_ALPH_GATE"
GATE_LAYOUT = "LAYOUT_HGSS_ECRUTEAKCITY_EASTGATE"


def gate_map(route_arrivals, ruins_arrivals):
    """Return a header and scripts. Route 32 has two lanes. The Ruins forecourt has three."""
    route_top, route_bottom = route_arrivals
    ruins_top, ruins_middle, ruins_bottom = ruins_arrivals
    header = dict(
        id=GATE_ID, name=GATE, layout=GATE_LAYOUT, music="MUS_LILYCOVE",
        region="REGION_HOENN", region_map_section="MAPSEC_JOHTO_ROUTE_32",
        requires_flash=False, weather="WEATHER_NONE", map_type="MAP_TYPE_INDOOR",
        allow_cycling=False, allow_escaping=False, allow_running=True,
        show_map_name=False, battle_scene="MAP_BATTLE_SCENE_NORMAL",
        connections=None, coord_events=[], bg_events=[],
        object_events=[
            # The deep DS booth is a solid back wall in the GBA projection.
            # Stand at its front so the guide remains available from the aisle.
            visitor(6, 6, "MAN_1", "Route32Gate_Guide"),
            visitor(3, 8, "BOY_1", "Route32Gate_Boy"),
            visitor(9, 5, "MAN_3", "Route32Gate_Visitor"),
        ],
        warp_events=[
            warp(10, 7, "MAP_JOHTO_ROUTE32", route_bottom),
            warp(1, 7, "MAP_RUINS_OF_ALPH", ruins_middle),
            warp(10, 6, "MAP_JOHTO_ROUTE32", route_top),
            warp(1, 6, "MAP_RUINS_OF_ALPH", ruins_top),
            warp(10, 8, "MAP_JOHTO_ROUTE32", route_bottom),
            warp(1, 8, "MAP_RUINS_OF_ALPH", ruins_bottom),
        ],
    )
    return header, GATE_SCRIPTS


# These tables belong to the shared, six-threshold GBA gatehouse geometry.
# Native OnReturn also handles the pose on a normal Save/Continue at a door.
GATE_SCRIPTS = f"""{GATE}_MapScripts::
    map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, Qa10_EcruteakCity_EastGate_ArrivalFacing_Table
    map_script MAP_SCRIPT_ON_RETURN_TO_FIELD, Qa10_EcruteakCity_EastGate_ArrivalFacing
    .byte 0

Route32Gate_Guide::
    msgbox Route32Gate_GuideText, MSGBOX_NPC
    end
Route32Gate_GuideText:
    .string "West for the RUINS OF ALPH.\\n"
    .string "East for ROUTE 32.$"

Route32Gate_Boy::
    msgbox Route32Gate_BoyText, MSGBOX_NPC
    end
Route32Gate_BoyText:
    .string "Do the marks on the stones look\\n"
    .string "like letters to you?$"

Route32Gate_Visitor::
    msgbox Route32Gate_VisitorText, MSGBOX_NPC
    end
Route32Gate_VisitorText:
    .string "I came down from VIOLET CITY\\n"
    .string "to look at the ruins.$"
"""
