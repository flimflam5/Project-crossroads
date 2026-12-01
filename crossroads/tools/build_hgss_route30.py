"""Reconstruct Route 30 using the HGSS permission grid and Johto donor tiles."""

import json
import struct
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 32, 96
LAYOUT = "LAYOUT_HGSS_ROUTE30"
ROUTE = "JohtoRoute30"
SOURCE = ROOT / "crossroads/hgss/canonical_events/johto-outdoor-geometry.json"
FLOOR, GRASS, TALL, WATER = 0, 1024, 2, 16
FOREST, CLIFF, STEP, LEDGE, DOOR = 32774, 32768, 1536, 32827, 32873
DOORS = (
    (11, 67, "MAP_JOHTO_ROUTE30_APRICORN_HOUSE"),
    (24, 6, "MAP_JOHTO_ROUTE30_MR_POKEMON_HOUSE"),
)
SIGNS = (
    (10, 75, "Johto_JohtoRoute30_Sign"),
    (17, 44, "HgssRoute30_Junction"),
    (5, 31, "HgssRoute30_North"),
    (22, 6, "HgssRoute30_HouseSign"),
)
RESIDENT = (4, 18)
CUT_TREE = (15, 7)
APRICORN_TREES = ((9, 67), (18, 5))
OFFSETS = {"MAP_CHERRYGROVE_CITY": -20, "MAP_JOHTO_ROUTE31": -32}
# Each row is a complete four- or five-tile section of the original building.
# The crop includes the bases. Its door cell anchors the whole facade.
APRICORN = (
    (0x2DD, 0x2DE, 0x2DF, 0x2E5),
    (0x2D9, 0x2DA, 0x2DB, 0x2DC),
    (0x2E1, 0x2E2, 0x2E3, 0x2E4),
    (0x2E9, 0x2EA, 0x2EB, 0x2EC),
)
MR_POKEMON = (
    (0x2F5, 0x2F6, 0x2F7, 0x2FD, 0x2FE),
    (0x2F8, 0x2F9, 0x2FA, 0x2FB, 0x2FC),
    (0x300, 0x301, 0x302, 0x303, 0x304),
    (0x308, 0x309, 0x2EB, 0x30B, 0x30C),
)
DIRECTIONS = ((0, -1), (-1, 0), (1, 0), (0, 1))


def permissions():
    area = json.loads(SOURCE.read_text())["areas"]["MAP_ROUTE_30"]
    assert area["dimensions"] == [WIDTH, HEIGHT]
    assert [(w["x"], w["y"]) for w in area["warps"]] == [(24, 6), (11, 67)]
    return [
        v
        for cell in sorted(area["cells"], key=lambda c: c["y"])
        for v in cell["permissions"]
    ]


def render(project):
    grid = permissions()

    def at(x, y):
        return grid[y * WIDTH + x] if 0 <= x < WIDTH and 0 <= y < HEIGHT else None

    def water(x, y):
        if at(x, y - 1) != WATER:
            return (
                0x1A5
                if at(x - 1, y) != WATER
                else 0x1A7 if at(x + 1, y) != WATER else 0x1A6
            )
        return (
            0x1A0
            if at(x - 1, y) != WATER
            else 0x1A2 if at(x + 1, y) != WATER else 0x1A1
        )

    def path(x, y):
        west, east, north, south = (
            at(x - 1, y),
            at(x + 1, y),
            at(x, y - 1),
            at(x, y + 1),
        )
        top = north == GRASS
        bottom = south == GRASS
        if west == GRASS:
            return 0xD3 if top else 0xE4 if bottom else 0xDB
        if east == GRASS:
            return 0xD5 if top else 0xE5 if bottom else 0xDD
        return 0xD4 if top else 0xE4 if bottom else 0xDC

    def cliff(x, y):
        # Classify the source cliff by its open face. Retain the broad solid
        # ridge even where its visual outside edge passes the DS map boundary.
        if at(x, y + 1) not in (None, CLIFF):
            return 0x079
        if at(x - 1, y) not in (None, CLIFF):
            return 0x070
        if at(x + 1, y) not in (None, CLIFF):
            return 0x072
        return 0x07C

    tree_tiles = {}
    for y in range(HEIGHT):
        for x in range(WIDTH - 1):
            if (
                (x, y) in tree_tiles
                or (x + 1, y) in tree_tiles
                or at(x, y) != FOREST
                or at(x + 1, y) != FOREST
            ):
                continue
            end = y
            while (
                at(x, end) == FOREST
                and at(x + 1, end) == FOREST
                and (x, end) not in tree_tiles
                and (x + 1, end) not in tree_tiles
            ):
                end += 1
            for yy in range(y, end):
                if yy == end - 1:
                    pair = (0x022, 0x023) if yy > y else (0x005, 0x005)
                elif yy == y:
                    pair = (0x012, 0x013)
                else:
                    pair = (0x01A, 0x01B) if (yy - y) % 2 else (0x014, 0x015)
                tree_tiles[x, yy], tree_tiles[x + 1, yy] = pair

    cells = []
    flowers = {
        (16, 45),
        (17, 45),
        (18, 45),
        (19, 43),
        (20, 44),
        (7, 30),
        (8, 30),
        (8, 74),
        (9, 74),
        (15, 73),
        (16, 72),
        (26, 9),
        (26, 10),
    }
    for y in range(HEIGHT):
        for x in range(WIDTH):
            p = at(x, y)
            if p == FLOOR:
                id_, flags = path(x, y), 0x3000
            elif p == GRASS:
                id_, flags = (4 if (x, y) in flowers else 1), 0x3000
            elif p == TALL:
                id_, flags = 0x0D, 0x3000
            elif p == WATER:
                id_, flags = water(x, y), 0x1000
            elif p == FOREST:
                id_, flags = tree_tiles.get((x, y), 0x005), 0x0400
            elif p in (CLIFF, DOOR):
                id_, flags = cliff(x, y), 0x0400
            elif p == STEP:
                id_, flags = 0x089, 0x3000
            elif p == LEDGE:
                id_, flags = 0x23B, 0x0400
            else:
                raise ValueError((x, y, p))
            value = flags | project(id_)
            # The neighboring Cherrygrove map streams this strip while its
            # original tilesets are loaded. Only shared tiles can appear here.
            if y >= HEIGHT - 7:
                if p == WATER:
                    value = 0x1170
                elif p in (FOREST, CLIFF):
                    value = 0x04C6
                elif p == TALL:
                    value = 0x300D
                else:
                    value = 0x3202 if p == FLOOR else 0x3001
                # Cherrygrove uses a three-wide road at entrance x23..25.
                if y == HEIGHT - 1:
                    value = 0x3202 if 3 <= x <= 5 else 0x04C6
            cells.append(value)

    for index, (door, rows) in enumerate(zip(DOORS, (APRICORN, MR_POKEMON))):
        x, y, _ = door
        for dy, row in enumerate(rows):
            for dx, tile in enumerate(row):
                if index == 0:
                    # The original donor door lies two tiles from the left edge.
                    # Mirroring the whole four-wide house gives us a door one
                    # tile from the left and leaves the tree at (9,67) on grass.
                    tx = x + 2 - dx
                    metatile = 0x3E0 + dy * 4 + dx
                else:
                    tx = x - 2 + dx
                    metatile = project(tile)
                flags = 0x3000 if tx == x and dy == 3 else 0x0400
                cells[(y - 3 + dy) * WIDTH + tx] = flags | metatile
    # HGSS's blocked frontage also covers the split-rail fence beside each
    # house. The 2D facade is narrower than that collision footprint.
    for x, y in (
        (21, 3),
        (21, 4),
        (21, 5),
        (21, 6),
        (8, 65),
        (8, 66),
        (8, 67),
        (9, 65),
    ):
        cells[y * WIDTH + x] = 0x0400 | project(0x0F4)
    for x, y, _ in SIGNS:
        cells[y * WIDTH + x] = 0x0400 | project(3)
    return cells


def public_mask(cells):
    """Mark dry public saves, genuine water, and fallback within dry public land."""
    forbidden = {RESIDENT, CUT_TREE, *APRICORN_TREES} | {
        (x, y) for x, y, _ in (*DOORS, *SIGNS)
    }

    def dry(x, y):
        value = cells[y * WIDTH + x]
        return not value & 0xC00 and value >> 12 == 3 and (x, y) not in forbidden

    # Parts of the upper east trail open only from the junction. Check that
    # both house approaches really belong to the two-way dry component.
    reachable = {(4, 95)}
    queue = deque(reachable)
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if (
                0 <= nx < WIDTH
                and 0 <= ny < HEIGHT
                and (nx, ny) not in reachable
                and dry(nx, ny)
            ):
                reachable.add((nx, ny))
                queue.append((nx, ny))
    required = {(x, y + 1) for x, y, _ in DOORS} | {(7, 0)}
    if not required <= reachable:
        raise ValueError(("Route 30 disconnected dry approach", required - reachable))
    return bytes(
        (
            5
            if (i % WIDTH, i // WIDTH) in reachable
            else 2 if v >> 12 == 1 and not v & 0xC00 else 0
        )
        for i, v in enumerate(cells)
    )


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    from build_hgss_route31_assets import project_cell

    if ROUTE not in maps:
        return
    cells = render(project_cell)
    mask = public_mask(cells)
    directory = "data/layouts/HgssRoute30"
    layout = dict(
        by_layout["LAYOUT_JOHTO_ROUTE30"],
        id=LAYOUT,
        name="HgssRoute30_Layout",
        width=WIDTH,
        height=HEIGHT,
        secondary_tileset="gTileset_HnsRoutes30And31",
        blockdata_filepath=directory + "/map.bin",
        border_filepath=directory + "/border.bin",
    )
    if LAYOUT not in by_layout:
        layouts.append(layout)
        by_layout[LAYOUT] = layout
    assert by_layout[LAYOUT] == layout
    m = maps[ROUTE]
    m["layout"] = LAYOUT
    m["warp_events"] = [
        dict(x=x, y=y, elevation=0, dest_map=name, dest_warp_id="0")
        for x, y, name in DOORS
    ]
    resident = m["object_events"][0]
    resident.update(x=RESIDENT[0], y=RESIDENT[1])
    m["object_events"] = [resident] + [
        dict(
            resident,
            x=x,
            y=y,
            graphics_id="OBJ_EVENT_GFX_APRICORN_TREE",
            script="HgssRoute30_ApricornTree",
        )
        for x, y in APRICORN_TREES
    ]
    m["object_events"].append(
        dict(
            resident,
            x=CUT_TREE[0],
            y=CUT_TREE[1],
            graphics_id="OBJ_EVENT_GFX_CUTTABLE_TREE",
            script="EventScript_CutTree",
            flag="FLAG_TEMP_11",
        )
    )
    say("HgssRoute30_ApricornTree", "A Green Apricorn tree grows here.")
    m["bg_events"] = [
        dict(
            type="sign",
            x=x,
            y=y,
            elevation=0,
            player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
            script=label,
        )
        for x, y, label in SIGNS
    ]
    say("HgssRoute30_Junction", "Mr. Pokémon's house lies to the northeast.", "SIGN")
    say("HgssRoute30_North", "Route 31 lies just ahead.", "SIGN")
    say("HgssRoute30_HouseSign", "Mr. Pokémon's house", "SIGN")
    for c in m["connections"]:
        c["offset"] = OFFSETS[c["map"]]
        other = next(other for other in maps.values() if other["id"] == c["map"])
        mirror = next(k for k in other["connections"] if k["map"] == m["id"])
        mirror["offset"] = -c["offset"]
    sizes[ROUTE] = (WIDTH, HEIGHT)
    tiles[ROUTE] = cells
    write(directory + "/map.bin", struct.pack("<3072H", *cells))
    write(directory + "/border.bin", struct.pack("<4H", *(0x04C6,) * 4))
    write(directory + "/safe_continue.bin", mask)
