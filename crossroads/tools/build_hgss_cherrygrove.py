"""Build the HGSS coastal city, preserving the three Black Ledger municipal locations."""

import copy
import json
import struct
from collections import deque
from pathlib import Path

from build_hgss_route30 import MR_POKEMON, DIRECTIONS
from build_hgss_route31_assets import MIRRORED_HOUSE as APRICORN
from build_hgss_route31_assets import ground_cell, project_cell

ROOT = Path(__file__).resolve().parents[2]
CITY = "CherrygroveCity"
WIDTH, HEIGHT = 64, 32
LAYOUT = "LAYOUT_HGSS_CHERRYGROVE"
DIRECTORY = "data/layouts/HgssCherrygrove"
SOURCE = ROOT / "crossroads/hgss/canonical_events/johto-outdoor-geometry.json"
# Existing warp IDs 0..4 remain valid for old saves returning from indoors.
DOORS = (
    (52, 7, "PokemonCenter_1F"),
    (43, 7, "Mart"),
    (44, 28, "Gym"),
    (35, 28, "Residence"),
    (53, 28, "Workshop"),
    (35, 15, "SouthwestHouse"),
    (46, 17, "GuideGentHouse"),
    (55, 21, "SoutheastHouse"),
)
NEW_IDS = {
    "SouthwestHouse": "SOUTHWEST_HOUSE",
    "GuideGentHouse": "GUIDE_GENT_HOUSE",
    "SoutheastHouse": "SOUTHEAST_HOUSE",
}
# All old resident identities and scripts are retained in the same local-ID order.
RESIDENTS = ((49, 23), (42, 15), (50, 18), (54, 12))
# Signs for the original five locations, the map board, and the canonical guide sign.
LOCAL_SIGNS = (
    (42, 12, "Johto_CherrygroveCity_Sign"),
    (50, 8, "Johto_AtlasBoard"),
    (51, 8, "Johto_CherrygroveCity_PokemonCenter_1F_Plaque"),
    (42, 8, "Johto_CherrygroveCity_Mart_Plaque"),
    (43, 29, "Johto_CherrygroveCity_Gym_Plaque"),
    (34, 29, "Johto_CherrygroveCity_Residence_Plaque"),
    (52, 29, "Johto_CherrygroveCity_Workshop_Plaque"),
    (44, 17, "HgssCherrygrove_GuideSign"),
)
CUSTOM_IDS = {0x2D0: 0x3D0, 0x2D4: 0x3D4, 0x2D1: 0x3D1, 0x2D2: 0x3D2, 0x2DC: 0x3DC}
ROUTE29_BORDER = range(14, 18)
ROUTE30_BORDER = range(35, 38)


def grid():
    a = json.loads(SOURCE.read_text())["areas"]["MAP_CHERRYGROVE"]
    assert a["dimensions"] == [WIDTH, HEIGHT]
    assert [(w["x"], w["y"]) for w in a["warps"]] == [
        (x, y) for x, y, _ in (DOORS[0], DOORS[1], *DOORS[5:])
    ]
    cells = sorted(a["cells"], key=lambda c: c["x"])
    return [
        v
        for y in range(HEIGHT)
        for cell in cells
        for v in cell["permissions"][y * 32 : y * 32 + 32]
    ]


def render():
    p = grid()
    result = []

    def perm(x, y):
        return p[y * WIDTH + x] if 0 <= x < WIDTH and 0 <= y < HEIGHT else None

    def paint(x, y, z):
        result[y * WIDTH + x] = z

    def ground(x, y):
        return 0x3000 | ground_cell(1)

    def tree(x, y):
        # Use a complete pair of canopy halves and roots along the edge.
        shade = (
            (0x12, 0x13)
            if perm(x, y - 1) != 32774
            else (
                (0x22, 0x23)
                if perm(x, y + 1) != 32774
                else (0x1A, 0x1B) if y % 2 else (0x14, 0x15)
            )
        )
        return 0x0400 | project_cell(shade[x % 2])

    for y in range(HEIGHT):
        for x in range(WIDTH):
            k = perm(x, y)
            if k == 32774:
                v = tree(x, y)
            elif k in (16, 21, 23):
                v = 0x1170
            elif k == 1313:
                v = 0x3124
            elif k == 0:
                v = 0x3000 | ground_cell(0xDC)
            elif k == 32843:
                # The pinned engine disables Rock Climb as a field move.
                # Keep the two source cliff cells and the Surf-only landings
                # accessible using visible, walkable coastal steps.
                v = 0x3000 | project_cell(0x089)
            elif k in (32768, 32873):
                if x < 31 and y >= 8:
                    v = 0x07D6
                elif y == 6 and x < 32:
                    v = 0x0400 | project_cell(0x079)
                elif y < 8 and x < 41:
                    v = tree(x, y)
                else:
                    v = 0x0400 | project_cell(5)
            elif k == 1024:
                v = ground(x, y)
            else:
                raise ValueError((x, y, k))
            result.append(v)
    # Place the large connected outcrops first. Isolated rocks use a one-cell
    # version composed from the same native ocean rock.
    unplaced = {
        (x, y) for y in range(8, HEIGHT) for x in range(31) if perm(x, y) == 32768
    }
    for x, y in sorted(unplaced, key=lambda p: (p[1], p[0])):
        square = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        if square <= unplaced:
            for dx, dy, id_ in (
                (0, 0, 0x150),
                (1, 0, 0x151),
                (0, 1, 0x158),
                (1, 1, 0x159),
            ):
                paint(x + dx, y + dy, 0x400 | id_)
            unplaced -= square
    # Dry beach and the tiny island meet the ocean at individual shoreline
    # corners. Keep these edge cells Surf-capable.
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if perm(x, y) != 23:
                continue
            above = perm(x, y - 1) == 1313
            below = perm(x, y + 1) == 1313
            left = perm(x - 1, y) == 1313
            right = perm(x + 1, y) == 1313
            water_id = (
                0x12D
                if above and left
                else (
                    0x12B
                    if above and right
                    else (
                        0x125
                        if left
                        else (
                            0x123
                            if right
                            else 0x12C if above else 0x3D7 if below else 0x170
                        )
                    )
                )
            )
            paint(x, y, 0x1000 | water_id)
    paint(18, 22, 0x3124)
    # Continue the same beach road through both live map buffers. Low shrubs
    # finish the walkable shoulders without drawing a canopy over Joe.
    for y in range(HEIGHT):
        if y in ROUTE29_BORDER:
            for x in range(60, WIDTH):
                paint(x, y, 0x3000 | ground_cell(0xDC))
        else:
            paint(63, y, 0x0400 | project_cell(5) if y in (13, 18) else tree(63, y))
    for x in range(WIDTH):
        if x in ROUTE30_BORDER:
            for y in (0, 1):
                paint(x, y, 0x3000 | ground_cell(0xDC))
        elif perm(x, 0) in (0, 1024):
            paint(x, 0, 0x0400 | project_cell(5))
    # Add the town's existing Residence, Community Hall and Workshop in one southern lane.
    # The western shore/islet, all original HGSS buildings and the eastern route remain intact.
    for y in range(25, 31):
        for x in range(32, 56):
            paint(x, y, ground(x, y))
    for y in range(22, 30):
        paint(50, y, 0x3000 | ground_cell(0xDC))
    for x in range(34, 55):
        paint(x, 29, 0x3000 | ground_cell(0xDC))
    for x, y in (
        (57, 8),
        (58, 8),
        (59, 8),
        (60, 8),
        (57, 9),
        (58, 9),
        (59, 9),
        (60, 9),
        (49, 24),
        (51, 24),
    ):
        paint(x, y, 0x3000 | project_cell(4))
    # Native service buildings retain their original, single visible entry.
    # Collision covers the roof too; the old top rows had been passable.
    native = struct.unpack(
        "<2400H", (ROOT / "data/layouts/SlateportCity/map.bin").read_bytes()
    )
    rectangles = {
        "PokemonCenter_1F": (18, 16),
        "Mart": (12, 23),
        "Gym": (4, 16),
        "Residence": (4, 16),
        "Workshop": (4, 16),
    }
    for x, y, name in DOORS:
        if name in rectangles:
            sx, sy = rectangles[name]
            for dy in range(4):
                for dx in range(4):
                    t = native[(sy + dy) * 40 + sx + dx] & 1023
                    paint(x - 1 + dx, y - 3 + dy, 0x0400 | CUSTOM_IDS.get(t, t))
        else:
            pattern = MR_POKEMON if name == "GuideGentHouse" else APRICORN
            for dy, row in enumerate(pattern):
                for dx, v in enumerate(row):
                    paint(x - 2 + dx, y - 3 + dy, 0x0400 | project_cell(v))
        if name not in ("PokemonCenter_1F", "Mart"):
            paint(x, y, 0x3000 | (result[y * WIDTH + x] & 1023))
        paint(x, y + 1, 0x3000 | ground_cell(0xDC))
    # The HGSS DS model footprints extend beyond the wall bases of a 2D house;
    # mark the extra space with solid greenery, leaving each threshold reachable.
    for x, y, _ in LOCAL_SIGNS:
        paint(x, y, 0x0403)
    return result


def dry_mask(cells):
    occupied = set(RESIDENTS) | {(x, y) for x, y, _ in [*LOCAL_SIGNS, *DOORS]}

    def walk(x, y):
        v = cells[y * WIDTH + x]
        return v >> 12 == 3 and not v & 0xC00 and (x, y) not in occupied

    q = deque([(36, 0)])
    seen = set(q)
    while q:
        x, y = q.popleft()
        for dx, dy in DIRECTIONS:
            a, b = x + dx, y + dy
            if 0 <= a < WIDTH and 0 <= b < HEIGHT and (a, b) not in seen and walk(a, b):
                seen.add((a, b))
                q.append((a, b))
    required = {(x, y + 1) for x, y, _ in DOORS} | {(63, y) for y in ROUTE29_BORDER}
    if required - seen:
        raise ValueError(("Cherrygrove public access", required - seen))
    return bytes(
        (
            5
            if (i % WIDTH, i // WIDTH) in seen
            else 2 if v >> 12 == 1 and not v & 0xC00 else 0
        )
        for i, v in enumerate(cells)
    )


def install(maps, sizes, tiles, layouts, by_layout, services, write, say):
    if CITY not in maps:
        return
    m = maps[CITY]
    cells = render()
    l = dict(
        by_layout["LAYOUT_CHERRYGROVE_CITY"],
        id=LAYOUT,
        name="HgssCherrygrove_Layout",
        width=WIDTH,
        height=HEIGHT,
        secondary_tileset="gTileset_HnsRoutes30And31",
        blockdata_filepath=DIRECTORY + "/map.bin",
        border_filepath=DIRECTORY + "/border.bin",
    )
    if LAYOUT not in by_layout:
        layouts.append(l)
        by_layout[LAYOUT] = l
    assert by_layout[LAYOUT] == l
    m["layout"] = LAYOUT
    for w, (x, y, name) in zip(m["warp_events"], DOORS[:5]):
        w.update(x=x, y=y)
    for x, y, name in DOORS[5:]:
        m["warp_events"].append(
            dict(
                x=x,
                y=y,
                elevation=0,
                dest_map="MAP_CHERRYGROVE_CITY_" + NEW_IDS[name],
                dest_warp_id="0",
            )
        )
    for o, (x, y) in zip(m["object_events"], RESIDENTS):
        o.update(x=x, y=y)
    m["bg_events"] = [
        dict(
            type="sign",
            x=x,
            y=y,
            elevation=0,
            player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
            script=script,
        )
        for x, y, script in LOCAL_SIGNS
    ]
    m["object_events"].append(
        dict(
            m["object_events"][0],
            x=18,
            y=22,
            graphics_id="OBJ_EVENT_GFX_FAT_MAN",
            script="HgssCherrygrove_Islander",
        )
    )
    say(
        "HgssCherrygrove_Islander",
        "The sand is warm. I can see the old guide's house from here.",
    )
    say("HgssCherrygrove_GuideSign", "Guide Gent's house.", "SIGN")
    for c in m["connections"]:
        c["offset"] = 32 if c["map"] == "MAP_JOHTO_ROUTE30" else 0
        other = next(o for o in maps.values() if o["id"] == c["map"])
        next(o for o in other["connections"] if o["map"] == m["id"])["offset"] = -c[
            "offset"
        ]
    next(s for s in services if s["map"] == m["id"]).update(
        x=52, y=8, respawn_x=8, respawn_y=13
    )
    sizes[CITY] = (WIDTH, HEIGHT)
    tiles[CITY] = cells
    write(DIRECTORY + "/map.bin", struct.pack("<2048H", *cells))
    write(DIRECTORY + "/safe_continue.bin", dry_mask(cells))
    write(DIRECTORY + "/border.bin", struct.pack("<4H", *(0x04C6,) * 4))


BASEMENT = "CherrygroveCity_PokemonCenter_B1F"


def append_rooms(plans):
    if all(p["name"] != BASEMENT for p in plans):
        plans.append(
            dict(
                name=BASEMENT,
                parent=CITY,
                kind="hgss",
                cluster="west",
                status="runtime-review-pending",
            )
        )


def read_json(path):
    return json.loads((ROOT / path).read_text())


def service_layout(name):
    e = "EcruteakCity_" + name
    area = read_json(f"data/maps/{e}/map.json")
    layout = next(
        l
        for l in read_json("data/layouts/layouts.json")["layouts"]
        if l["id"] == area["layout"]
    )
    buf = (ROOT / layout["blockdata_filepath"]).read_bytes()
    return area, layout, list(struct.unpack("<" + str(len(buf) // 2) + "H", buf))


def stage_basement(write):
    m, l, arr = service_layout("PokemonCenter_B1F")
    m.update(
        name=BASEMENT,
        id="MAP_CHERRYGROVE_CITY_POKEMON_CENTER_B1F",
        region_map_section="MAPSEC_CHERRYGROVE_CITY",
        music="MUS_POKE_CENTER",
    )
    m["warp_events"][0]["dest_map"] = "MAP_CHERRYGROVE_CITY_POKEMON_CENTER_1_F"
    write("data/maps/" + BASEMENT + "/map.json", json.dumps(m, indent=2) + "\n")
    write(
        "data/maps/" + BASEMENT + "/scripts.inc",
        BASEMENT + "_MapScripts::\n    .byte 0\n",
    )
    return {BASEMENT: (m, l, arr)}


def install_services(maps, sizes, tiles, write, say):
    # The HGSS map models, every permission, and every placed prop in these
    # three buildings are identical to Ecruteak's. Use that actual geometry.
    for suffix, refs in [("PokemonCenter_1F", "POKECENTER_1F"), ("Mart", "POKEMART")]:
        name = CITY + "_" + suffix
        m = maps[name]
        source, layout, data = service_layout(suffix)
        m["layout"] = layout["id"]
        sizes[name] = (layout["width"], layout["height"])
        tiles[name] = data
        m["object_events"] = [
            e for e in m["object_events"] if e.get("script") != "LedgerRail_Clerk"
        ]
        actors = m["object_events"]
        warps = copy.deepcopy(source["warp_events"])
        for i, w in enumerate(warps):
            w["dest_map"] = (
                "MAP_CHERRYGROVE_CITY"
                if i < 2
                else "MAP_CHERRYGROVE_CITY_POKEMON_CENTER_B1F"
            )
            w["dest_warp_id"] = "0" if suffix == "PokemonCenter_1F" or i == 2 else "1"
        m["warp_events"] = warps
        m["bg_events"] = copy.deepcopy(source["bg_events"])
        if suffix == "PokemonCenter_1F":
            actors[0].update(x=8, y=11)
            actors[1].update(x=4, y=18)
            actors.extend(
                copy.deepcopy(
                    [
                        e
                        for e in source["object_events"][2:]
                        if e.get("script") != "LedgerRail_Clerk"
                    ]
                )
            )
            for x, y, gfx, script, text in (
                (
                    6,
                    13,
                    "FAT_MAN",
                    "HgssCherrygrove_Waiting",
                    "The sea breeze reaches right into town.",
                ),
                (
                    11,
                    16,
                    "GENTLEMAN",
                    "HgssCherrygrove_Gent",
                    "I walk over here from the old guide’s house.",
                ),
                (
                    2,
                    16,
                    "WOMAN_1",
                    "HgssCherrygrove_Woman",
                    "My Pokémon are resting after our walk.",
                ),
            ):
                template = dict(
                    actors[1],
                    x=x,
                    y=y,
                    graphics_id="OBJ_EVENT_GFX_" + gfx,
                    script=script,
                )
                actors.append(template)
                say(script, text.replace("’", "'"))
        else:
            actors[0].update(x=2, y=6)
            actors[1].update(x=7, y=4)
            actors.append(copy.deepcopy(source["object_events"][2]))
            boy = dict(
                actors[1],
                # The projected GBA display extends one cell beyond the DS
                # model, so place its browsing customer in the neighboring aisle.
                x=6,
                y=9,
                graphics_id="OBJ_EVENT_GFX_LITTLE_BOY",
                script="HgssCherrygrove_Shopper",
            )
            actors.append(boy)
            say(boy["script"], "I like to check the shelves before a trip.")

        prefix, start = (
            ("center", (8, 18)) if suffix == "PokemonCenter_1F" else ("mart", (4, 10))
        )
        if suffix == "PokemonCenter_1F":
            from build_johto_transport import apply_header
            apply_header(m)
        write(
            DIRECTORY + "/" + prefix + "_continue.bin",
            service_mask(m, layout, data, start),
        )


def service_mask(area, layout, cells, start):
    width, height = layout["width"], layout["height"]
    forbidden = {
        (e["x"], e["y"]) for k in ("object_events", "warp_events") for e in area[k]
    }
    q = deque([start])
    seen = set(q)
    while q:
        x, y = q.popleft()
        for dx, dy in DIRECTIONS:
            a, b = x + dx, y + dy
            if (
                not (0 <= a < width and 0 <= b < height)
                or (a, b) in seen
                or (a, b) in forbidden
            ):
                continue
            value = cells[b * width + a]
            if value >> 12 != 3 or value & 0xC00:
                continue
            seen.add((a, b))
            q.append((a, b))
    return bytes(5 if (i % width, i // width) in seen else 0 for i in range(len(cells)))
