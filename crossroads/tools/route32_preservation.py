"""Later Johto additions allowed by the historic map/save regression tests."""

from validate_hgss_route32 import ROOMS as ROUTE32_ROOMS
from validate_johto_original_contracts import installed_original_rooms, appended_heals

# The map group is append-only. Keep the historic order explicit even when
# named location classes are implemented in separate generators.
ROOMS = ROUTE32_ROOMS + [
    "JohtoRoute30_ApricornHouse",
    "JohtoRoute30_MrPokemonHouse",
    "RuinsOfAlph_ResearchCenter",
    "JohtoRoute29_Route46Gate",
    "CherrygroveCity_SouthwestHouse",
    "CherrygroveCity_GuideGentHouse",
    "CherrygroveCity_SoutheastHouse",
    "CherrygroveCity_PokemonCenter_B1F",
    "NewBarkLab_2F",
    "NewBarkTown_Residence_2F",
    "NewBarkTown_NeighborHouse",
    "NewBarkTown_NeighborHouse_2F",
    "JohtoRoute36_ParkGate",
    "JohtoRoute36_AlphGate",
] + installed_original_rooms()

# Independent of the map generators and mutable live data.
HEAL = {
    "id": "HEAL_LOCATION_JOHTO_ROUTE32",
    "map": "MAP_JOHTO_ROUTE32",
    "x": 20,
    "y": 138,
    "respawn_map": "MAP_JOHTO_ROUTE32_POKEMON_CENTER_1_F",
    "respawn_npc": "LOCALID_JOHTO_ROUTE32_NURSE",
    "respawn_x": 8,
    "respawn_y": 13,
}


def added_heals():
    return [HEAL, *appended_heals()]


def restore_ruins_east_connection(header):
    """Check each gate lane before comparing the other events with the old whole-file hash."""
    from validate_alph_public import WORLD, validate
    if header["layout"] == WORLD:
        header.update(validate(header))
    gate = "MAP_JOHTO_ROUTE32_ALPH_GATE"
    assert header["warp_events"][6:] == [dict(x=25, y=16, elevation=0,
                dest_map="MAP_RUINS_OF_ALPH_RESEARCH_CENTER", dest_warp_id="0")]
    assert header["bg_events"][-2:] == [
        dict(type="sign",x=x,y=16,elevation=0,player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
             script="RuinsOfAlph_ResearchCenter_ExteriorSign") for x in (26,27)
    ]
    del header["bg_events"][-2:]
    assert header["warp_events"][3:6] == [
        dict(x=39, y=y, elevation=0, dest_map=gate, dest_warp_id=warp)
        for y, warp in ((17, "3"), (18, "1"), (19, "5"))
    ]
    assert header["connections"] == [dict(map="MAP_JOHTO_ROUTE36", direction="up", offset=-8)]
    del header["warp_events"][3:]
    header["connections"].append(dict(map="MAP_JOHTO_ROUTE32", offset=-14, direction="right"))
