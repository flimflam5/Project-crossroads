"""Later Route 32 additions allowed by the historic map/save regression tests."""

from validate_hgss_route32 import ROOMS as ROUTE32_ROOMS

# The map group is append-only. Keep the historic order explicit even when
# named location classes are implemented in separate generators.
ROOMS = ROUTE32_ROOMS + ["JohtoRoute30_ApricornHouse", "JohtoRoute30_MrPokemonHouse",
                         "RuinsOfAlph_ResearchCenter", "JohtoRoute29_Route46Gate"]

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


def restore_ruins_east_connection(header):
    """Check each gate lane before comparing the other events with the old whole-file hash."""
    gate = "MAP_JOHTO_ROUTE32_ALPH_GATE"
    assert header["warp_events"][3:] == [
        dict(x=39, y=y, elevation=0, dest_map=gate, dest_warp_id=warp)
        for y, warp in ((17, "3"), (18, "1"), (19, "5"))
    ]
    assert header["connections"] == [dict(map="MAP_JOHTO_ROUTE36", direction="up", offset=-8)]
    del header["warp_events"][3:]
    header["connections"].append(dict(map="MAP_JOHTO_ROUTE32", offset=-14, direction="right"))
