"""Route 32 roadside Pokémon Center maps, entrance and whiteout service.

The parent network generator owns the append-only map and heal tables. These
headers share standard Center layouts with Ecruteak, as HGSS shares 0073/0077.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIRST = "JohtoRoute32_PokemonCenter_1F"
BASEMENT = "JohtoRoute32_PokemonCenter_B1F"
FIRST_ID = "MAP_JOHTO_ROUTE32_POKEMON_CENTER_1_F"
BASEMENT_ID = "MAP_JOHTO_ROUTE32_POKEMON_CENTER_B1F"
HEAL_ID = "HEAL_LOCATION_JOHTO_ROUTE32"
NURSE_ID = "LOCALID_JOHTO_ROUTE32_NURSE"
EXTERIOR_DOOR = (20, 130)
CENTER_NAMES = (FIRST, BASEMENT)


def center_heal(door_x=20, door_y=130):
    """The outdoor landing is below the threshold. Blackout faces the nurse."""
    return dict(id=HEAL_ID, map="MAP_JOHTO_ROUTE32", x=door_x, y=door_y + 1,
                respawn_map=FIRST_ID, respawn_npc=NURSE_ID,
                respawn_x=8, respawn_y=13)


def visitor(x, y, graphic, script, facing="DOWN"):
    return dict(graphics_id="OBJ_EVENT_GFX_" + graphic, x=x, y=y, elevation=3,
                movement_type="MOVEMENT_TYPE_FACE_" + facing,
                movement_range_x=0, movement_range_y=0,
                trainer_type="TRAINER_TYPE_NONE", trainer_sight_or_berry_tree_id="0",
                script=script, flag="0")


def warp(x, y, destination, index):
    return dict(x=x, y=y, elevation=0, dest_map=destination, dest_warp_id=str(index))


def center_maps(exterior_warp_ids):
    """Map name -> (header, scripts). The single outside door accepts both mat halves."""
    exterior_idx, = exterior_warp_ids
    plan = json.loads((ROOT / "crossroads/hgss/contracts/violet-services-qa09.json").read_text())
    rooms = {room["source_header"]: room["map"] for room in plan["rooms"]}
    first = rooms["MAP_VIOLET_POKECENTER_1F"]
    basement = rooms["MAP_VIOLET_POKECENTER_B1F"]
    first.update(name=FIRST, id=FIRST_ID,
                 layout="LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_1F",
                 region_map_section="MAPSEC_JOHTO_ROUTE_32")
    basement.update(name=BASEMENT, id=BASEMENT_ID,
                    layout="LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_B1F",
                    region_map_section="MAPSEC_JOHTO_ROUTE_32")
    nurse = visitor(8, 11, "NURSE", "Route32Center_Nurse")
    nurse["local_id"] = NURSE_ID
    # Elevated DS desks project into the existing 2D counter row.
    desks = [visitor(x, 2, "LINK_RECEPTIONIST", "Hgss_CommunicationDesk")
             for x in (2, 6, 11)]
    first["object_events"] = [nurse, *desks,
                              visitor(4, 15, "FISHERMAN", "Route32Center_Fisher"),
                              visitor(12, 12, "WOMAN_1", "Route32Center_Walker"),
                              visitor(1, 18, "MAN_1", "Route32Center_Collector", "RIGHT")]
    first["warp_events"] = [warp(8, 19, "MAP_JOHTO_ROUTE32", exterior_idx),
                            warp(9, 19, "MAP_JOHTO_ROUTE32", exterior_idx),
                            warp(14, 17, BASEMENT_ID, 0)]
    # The full B1F terminal in the shared GBA layout has a facing interaction.
    basement_contract = ROOT / "crossroads/hgss/contracts/center-basement-qa09.json"
    basement["bg_events"] = json.loads(basement_contract.read_text())["new_bg_events"]
    basement["warp_events"] = [warp(14, 10, FIRST_ID, 2)]
    return {
        FIRST: (first, FIRST_SCRIPTS),
        BASEMENT: (basement, f"{BASEMENT}_MapScripts::\n    .byte 0\n"),
    }


FIRST_SCRIPTS = f"""{FIRST}_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Route32Center_OnTransition
    map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
    .byte 0

Route32Center_OnTransition::
    setrespawn {HEAL_ID}
    end

Route32Center_Nurse::
    setvar VAR_0x800B, {NURSE_ID}
    call Common_EventScript_PkmnCenterNurse
    waitmessage
    waitbuttonpress
    release
    end

Route32Center_Fisher::
    msgbox Route32Center_FisherText, MSGBOX_NPC
    end
Route32Center_FisherText:
    .string "See the pier up the road?\\n"
    .string "I fish off the far end.$"

Route32Center_Walker::
    msgbox Route32Center_WalkerText, MSGBOX_NPC
    end
Route32Center_WalkerText:
    .string "Which item should my POKéMON\\n"
    .string "hold for the walk through the cave?$"

Route32Center_Collector::
    msgbox Route32Center_CollectorText, MSGBOX_NPC
    end
Route32Center_CollectorText:
    .string "I collect APRICORNS. Have you\\n"
    .string "seen the trees near AZALEA?$"
"""
