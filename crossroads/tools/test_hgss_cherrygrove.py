"""Check Cherrygrove geography, coast, local doors, respawn and source service models."""

import json
import struct
from pathlib import Path
from build_hgss_cherrygrove import (
    CITY,
    DIRECTORY,
    DOORS,
    NEW_IDS,
    LOCAL_SIGNS,
    RESIDENTS,
    WIDTH,
    HEIGHT,
    render,
    dry_mask,
)

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads((ROOT / path).read_text())


def area(n):
    return read("data/maps/" + n + "/map.json")


def main():
    city = area(CITY)
    d = ROOT / DIRECTORY
    cells = struct.unpack("<2048H", (d / "map.bin").read_bytes())
    mask = (d / "safe_continue.bin").read_bytes()
    assert list(cells) == render() and mask == dry_mask(cells)
    assert [(o["x"], o["y"]) for o in city["object_events"]] == [*RESIDENTS, (18, 22)]
    assert [(o["x"], o["y"], o["script"]) for o in city["bg_events"]] == list(
        LOCAL_SIGNS
    )
    attrs = [
        (ROOT / ("data/tilesets/" + q + "/metatile_attributes.bin")).read_bytes()
        for q in ("primary/general", "secondary/hns_routes30_31")
    ]

    def behavior(x, y):
        v = cells[y * WIDTH + x] & 1023
        return struct.unpack_from("<H", attrs[v // 512], (v % 512) * 2)[0] & 255

    ids = {
        area(n)["id"]: n
        for n in read("data/maps/map_groups.json")["gMapGroup_CrossroadsOlivine"]
        + read("data/maps/map_groups.json")["gMapGroup_CrossroadsJohtoExpansion"]
    }
    for wid, (x, y, _) in enumerate(DOORS):
        w = city["warp_events"][wid]
        assert (w["x"], w["y"]) == (x, y) and w["dest_warp_id"] == "0"
        target = area(ids[w["dest_map"]])
        assert target["warp_events"][0]["dest_map"] == city["id"]
        for back in target["warp_events"]:
            if back["dest_map"] == city["id"]:
                assert back["dest_warp_id"] == str(wid)
        assert (
            mask[(y + 1) * WIDTH + x] == 5
            and cells[y * WIDTH + x - 1] & 0xC00
            and cells[y * WIDTH + x + 1] & 0xC00
        )
        if wid < 2:
            assert behavior(x, y) == 0x69
        else:
            assert (
                behavior(x, y) == 0x60
                and (cells[y * WIDTH + x] >> 12) == 3
                and not cells[y * WIDTH + x] & 0xC00
            )
    assert all(
        behavior(i % 64, i // 64) in (0x10, 0x15) for i, v in enumerate(mask) if v == 2
    )
    for x, y in [(13, 6), (13, 7), (18, 22)]:
        assert cells[64 * y + x] >> 12 == 3 and not cells[64 * y + x] & 0xC00
    from build_hgss_route31_assets import ground_cell
    route_tiles = {
        n: struct.unpack('<' + str((ROOT / loc).stat().st_size // 2) + 'H', (ROOT / loc).read_bytes())
        for n, loc in [('north', 'data/layouts/HgssRoute30/map.bin'), ('east', 'data/layouts/HgssRoute29/map.bin')]
    }
    east_layout = next(l for l in read("data/layouts/layouts.json")["layouts"] if l["id"] == area("JohtoRoute29")["layout"])
    for y in range(14,18):
        assert cells[y * WIDTH + 63] == route_tiles['east'][y * east_layout["width"]] == 0x3000 | ground_cell(0xDC)
    for x in range(35,38):
        assert cells[x] == route_tiles['north'][95 * 32 + x - 32] == 0x3000 | ground_cell(0xDC)
    assert all(mask[y * 64 + 63] == 5 for y in range(14, 18))
    assert all(mask[x] == 5 for x in range(35, 38))
    assert [(c["map"], c["offset"]) for c in city["connections"]] == [
        ("MAP_JOHTO_ROUTE30", 32),
        ("MAP_JOHTO_ROUTE29", 0),
    ]
    cg = read("crossroads/hgss/canonical_events/cherrygrove-geometry.json")
    e = read("crossroads/hgss/canonical_events/ecruteak-interior-geometry.json")
    for model, local in [
        ("POKEMART", "Mart"),
        ("POKECENTER_1F", "PokemonCenter_1F"),
        ("POKECENTER_B1F", "PokemonCenter_B1F"),
    ]:
        assert (
            cg["MAP_CHERRYGROVE_" + model]["chunks"]
            == e["MAP_ECRUTEAK_" + model]["chunks"]
        )
        s = area(CITY + "_" + local)
        assert s["layout"] == area("EcruteakCity_" + local)["layout"]
        assert s["region_map_section"] == "MAPSEC_CHERRYGROVE_CITY"
        layout=next(l for l in read("data/layouts/layouts.json")["layouts"] if l["id"]==s["layout"])
        data=(ROOT/layout["blockdata_filepath"]).read_bytes()
        for obj in s["object_events"]:
            offset=2*(obj["y"]*layout["width"]+obj["x"])
            assert not struct.unpack_from("<H",data,offset)[0]&0xc00,(s["name"],obj["x"],obj["y"],"NPC on furniture")

    c = area(CITY + "_PokemonCenter_1F")
    b = area(CITY + "_PokemonCenter_B1F")
    assert (
        c["warp_events"][2]["x"],
        c["warp_events"][2]["y"],
        c["warp_events"][2]["dest_map"],
    ) == (14, 17, b["id"])
    assert b["warp_events"][0] == dict(
        x=14, y=10, elevation=0, dest_map=c["id"], dest_warp_id="2"
    )
    heal = next(
        row
        for row in read("src/data/heal_locations.json")["heal_locations"]
        if row["id"] == "HEAL_LOCATION_CHERRYGROVE_CITY"
    )
    assert (heal["x"], heal["y"], heal["respawn_x"], heal["respawn_y"]) == (
        52,
        8,
        8,
        13,
    )
    print(
        f"Cherrygrove static checks PASS: 8 backed doors, 2 connections, local basement, 3 source models, {mask.count(5)} public dry tiles, {mask.count(2)} Surf cells."
    )


if __name__ == "__main__":
    main()
