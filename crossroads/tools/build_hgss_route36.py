"""Install three HGSS Route 36 cells and the National Park and Alph gates."""

from collections import deque
import hashlib
import json
from build_hgss_route31_assets import ROOT, pack, project_cell, shorts
from build_hgss_route32_center import visitor, warp
from tileset_registration import upsert

ROUTE = "JohtoRoute36"
WEST = "JohtoRoute36_ParkGate"
SOUTH = "JohtoRoute36_AlphGate"
ROOMS = [WEST, SOUTH]
RID = "MAP_JOHTO_ROUTE36"
WID = "MAP_JOHTO_ROUTE36_PARK_GATE"
SID = "MAP_JOHTO_ROUTE36_ALPH_GATE"
D = ROOT / "crossroads/donor/hns-route36"
LAYOUT = "LAYOUT_HGSS_ROUTE36"
SOURCE_WIDTH, WIDTH, HEIGHT = 96, 102, 32
# Four private General metatiles copy the gravel threshold with a distinct
# directional warp. No graphics data, shared General tiles or callbacks change.
EAST, WESTWARD, NORTH, DOWN = 0x1F9, 0x1FA, 0x1FB, 0x1FC
SYMBOL = "HgssRoute36GateBuffer"


def register(write):
    path = "data/tilesets/primary/route36_gate_buffer"
    prior = "data/tilesets/primary/general"
    meta = list(shorts(ROOT / prior / "metatiles.bin"))
    attrs = list(shorts(ROOT / prior / "metatile_attributes.bin"))
    for i, b in zip((EAST, WESTWARD, NORTH, DOWN), (0x62, 0x63, 0x64, 0x65)):
        meta[i * 8 : i * 8 + 8] = meta[0x121 * 8 : 0x121 * 8 + 8]
        attrs[i] = 0x1000 | b
    write(path + "/metatiles.bin", pack(meta))
    write(path + "/metatile_attributes.bin", pack(attrs))
    sections = {
        "src/data/tilesets/metatiles.h": f'const u16 gMetatiles_{SYMBOL}[] = INCBIN_U16("{path}/metatiles.bin");\nconst u16 gMetatileAttributes_{SYMBOL}[] = INCBIN_U16("{path}/metatile_attributes.bin");',
        "src/data/tilesets/headers.h": f"const struct Tileset gTileset_{SYMBOL} = {{ .isCompressed=TRUE, .isSecondary=FALSE, .tiles=gTilesetTiles_General, .palettes=gTilesetPalettes_General, .metatiles=gMetatiles_{SYMBOL}, .metatileAttributes=gMetatileAttributes_{SYMBOL}, .callback=InitTilesetAnim_General }};",
        "include/tilesets.h": f"extern const struct Tileset gTileset_{SYMBOL};",
    }
    for key, body in sections.items():
        start, end = "// BEGIN ROUTE36 GATE BUFFER", "// END ROUTE36 GATE BUFFER"
        write(
            key,
            upsert(
                (ROOT / key).read_text(),
                start,
                end,
                f"{start}\n#if !IS_FRLG\n{body}\n#endif\n{end}",
                externs=key == "include/tilesets.h",
            ),
        )


def reference():
    facts = json.loads(
        (
            ROOT / "crossroads/hgss/canonical_events/johto-outdoor-geometry.json"
        ).read_text()
    )["areas"]["MAP_ROUTE_36"]
    assert facts["dimensions"] == [96, 32]
    assert [(w["x"], w["y"]) for w in facts["warps"]] == [
        (22, 14),
        (22, 13),
        (78, 28),
        (79, 28),
        (95, 22),
        (95, 23),
    ]
    return {
        (32 * c["x"] + i % 32, i // 32): v
        for c in facts["cells"]
        for i, v in enumerate(c["permissions"])
    }


def public(grid):
    start = (95, 22)
    q = deque([start])
    seen = {start}
    while q:
        x, y = q.popleft()
        for pt in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if pt not in seen and pt in grid and not grid[pt] & 0x8000:
                seen.add(pt)
                q.append(pt)
    return seen


def terrain():
    grid = reference()
    access = public(grid)
    manifest = json.loads((D / "provenance.json").read_text())
    doorfile = D / "Route36_hns.bin"
    assert hashlib.sha256(doorfile.read_bytes()).hexdigest() == manifest["sha256"]
    donor = shorts(doorfile)

    def sample(x, y):
        return donor[y * 66 + x] & 1023

    cells = []
    for y in range(HEIGHT):
        for x in range(SOURCE_WIDTH):
            v = grid[x, y]
            walk = (x, y) in access
            if y < 7:
                tile = 0xC6 if not walk else 0x121 if v == 0 else 0x001
            elif not walk:
                xx = x - x % 2
                yy = y - y % 3
                if all(
                    grid.get((xx + dx, yy + dy)) == 0x8006
                    for dx in (0, 1)
                    for dy in range(3)
                ):
                    mid = (14, 26, 34)[y % 3] + x % 2
                elif v == 0x8000 and x in (34, 35, 52, 53) and 17 <= y <= 30:
                    mid = 112 if x in (34, 52) else 114
                else:
                    mid = 5
                tile = project_cell(mid)
            elif v == 2:
                tile = project_cell(13)
            elif v == 1536:
                tile = project_cell(137)
            elif v == 0:
                edge = lambda dx, dy: grid.get((x + dx, y + dy)) == 1024
                north, south, left, right = (
                    edge(0, -1),
                    edge(0, 1),
                    edge(-1, 0),
                    edge(1, 0),
                )
                mid = (
                    (211 if left else 213 if right else 212)
                    if north
                    else (
                        (227 if left else 229 if right else 228)
                        if south
                        else 219 if left else 221 if right else 220
                    )
                )
                tile = project_cell(mid)
            else:
                tile = project_cell((0, 1, 8, 9)[x % 2 + 2 * (y % 2)])
            # HGSS places the side gate inside this entire six-by-seven
            # rectangle. Extend the donor's side-on roof across its footprint.
            if 16 <= x <= 21 and 10 <= y <= 16:
                tile = project_cell(
                    sample(10 + x - 16, (17, 17, 18, 18, 18, 19, 20)[y - 10])
                )
            if 76 <= x <= 81 and y >= 29:
                tile = project_cell(
                    sample(54 + min(4, (x - 76) * 5 // 6), 26 + min(2, y - 29))
                )
            # East gate stands on the Violet side of the DS boundary. The
            # matching western field entrance is reached by moving right here.
            if (x, y) in ((95, 22), (95, 23)):
                tile = project_cell(312)
            elif (x, y) in ((22, 13), (22, 14)):
                tile = project_cell(316)
            elif (x, y) in ((78, 28), (79, 28)):
                tile = project_cell(377 if x == 78 else 379)
            elif (x, y) in ((26, 31), (27, 31)):
                tile = DOWN
            if (x, y) in ((25, 11), (75, 24), (89, 20)):
                tile = 3
                walk = False
            cells.append((0x3000 if walk else 0x400) | tile)
        # Six blocked display columns render the remainder of the Violet gate
        # at the east edge. World coordinates of every playable cell stay put.
        for column in range(6):
            tile = 0xC6
            if 19 <= y <= 25:
                tile = project_cell(
                    sample(10 + column, (17, 17, 18, 18, 18, 19, 20)[y - 19])
                )
            cells.append(0x400 | tile)
    return cells


def add_rooms(plans):
    for name in ROOMS:
        if not any(p["name"] == name for p in plans):
            plans.append(
                dict(
                    name=name,
                    parent=ROUTE,
                    kind="route36_room",
                    cluster="west",
                    status="runtime-review-pending",
                )
            )


def rooms():
    def base(name, idx, layout, objects, events):
        return dict(
            id=idx,
            name=name,
            layout=layout,
            music="MUS_LILYCOVE",
            region="REGION_HOENN",
            region_map_section="MAPSEC_JOHTO_ROUTE_36",
            requires_flash=False,
            weather="WEATHER_NONE",
            map_type="MAP_TYPE_INDOOR",
            allow_cycling=False,
            allow_escaping=False,
            allow_running=True,
            show_map_name=False,
            battle_scene="MAP_BATTLE_SCENE_NORMAL",
            connections=None,
            object_events=objects,
            warp_events=events,
            coord_events=[],
            bg_events=[],
        )

    park = "MAP_NATIONAL_PARK"
    ruins = "MAP_RUINS_OF_ALPH"
    west = base(
        WEST,
        WID,
        "LAYOUT_HGSS_ECRUTEAKCITY_EASTGATE",
        [
            visitor(5, 6, "MAN_1", "Route36Park_Attendant"),
            visitor(2, 5, "MAN_3", "Route36Park_Parkkeeper"),
        ],
        [
            warp(10, 7, RID, 2),
            warp(1, 7, park, 1),
            warp(10, 6, RID, 3),
            warp(1, 6, park, 0),
            warp(10, 8, RID, 2),
            warp(1, 8, park, 2),
        ],
    )
    south = base(
        SOUTH,
        SID,
        "LAYOUT_JOHTO_ROUTE29_ROUTE46_GATE",
        [
            visitor(3, 7, "MAN_1", "Route36Alph_Attendant"),
            visitor(7, 9, "OLD_MAN", "Route36Alph_Visitor"),
        ],
        [warp(5, 2, RID, 4), warp(5, 12, ruins, 7)],
    )
    return {WEST: west, SOUTH: south}


def room_scripts(name):
    if name == WEST:
        hooks = "    map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, Qa10_EcruteakCity_EastGate_ArrivalFacing_Table\n    map_script MAP_SCRIPT_ON_RETURN_TO_FIELD, Qa10_EcruteakCity_EastGate_ArrivalFacing\n"
        lines = [
            ("Route36Park_Attendant", "NATIONAL PARK is through\\nthe west door."),
            ("Route36Park_Parkkeeper", "The east exit leads to\\nROUTE 36."),
        ]
    else:
        hooks = ""
        lines = [
            ("Route36Alph_Attendant", "The RUINS OF ALPH lie\\nto the south."),
            ("Route36Alph_Visitor", "I came from VIOLET CITY\\nto see the ruins."),
        ]
    s = f"{name}_MapScripts::\n{hooks}    .byte 0\n"
    for label, text in lines:
        s += f'\n{label}::\n    msgbox {label}_Text, MSGBOX_NPC\n    end\n{label}_Text:\n    .string "{text}$"\n'
    return s


def install_ruins(map_header, cells, layout):
    """Replace the old northern blank road with the actual Alph gate threshold."""
    assert layout["width"] == 40
    entrances = [warp(x, 5, SID, 1) for x in (14, 15)]
    if layout["height"] == 64:
        assert map_header["warp_events"][7:9] == entrances
        assert all(c["map"] != RID for c in map_header["connections"] or [])
        return
    assert layout["height"] == 36 and len(map_header["warp_events"]) == 7
    assert not {EAST, WESTWARD, NORTH, DOWN}.intersection(t & 1023 for t in cells)
    layout["primary_tileset"] = "gTileset_" + SYMBOL
    # In this installed 40×36 forecourt the former north approach ends in
    # the middle of the map boundary. The HGSS gate is five tiles south.
    for y in range(3):
        for x in range(19, 22):
            cells[y * 40 + x] = 0x4C6
    # The signs and stonework indicate the gate across the north edge.
    # Use the full two-cell path when arriving from either side.
    for y in range(2, 5):
        for x in range(13, 17):
            cells[y * 40 + x] = 0x4C6
    for x in (13, 16):
        cells[5 * 40 + x] = 0x4C6
    for x in (14, 15):
        cells[5 * 40 + x] = 0x3000 | NORTH
        cells[6 * 40 + x] = 0x3121
        map_header["warp_events"].append(warp(x, 5, SID, 1))
    map_header["connections"] = [
        c for c in map_header["connections"] or [] if c["map"] != RID
    ] or None


def install(maps, sizes, tiles, layouts, bylayout, write, say):
    register(write)
    m = maps[ROUTE]
    old = bylayout[m["layout"]]
    data = terrain()
    folder = "data/layouts/HgssRoute36"
    layout = dict(
        old,
        id=LAYOUT,
        name="HgssRoute36_Layout",
        width=WIDTH,
        height=HEIGHT,
        primary_tileset="gTileset_" + SYMBOL,
        secondary_tileset="gTileset_HnsRoutes30And31",
        blockdata_filepath=folder + "/map.bin",
        border_filepath=folder + "/border.bin",
    )
    if LAYOUT not in bylayout:
        layouts.append(layout)
        bylayout[LAYOUT] = layout
    bylayout[LAYOUT].update(layout)
    write(layout["blockdata_filepath"], pack(data))
    write(layout["border_filepath"], pack([0x4C6] * 4))
    m["layout"] = LAYOUT
    tiles[ROUTE] = data
    sizes[ROUTE] = WIDTH, HEIGHT
    m["connections"] = [dict(map="MAP_JOHTO_ROUTE37", direction="up", offset=25)]
    back = next(c for c in maps["JohtoRoute37"]["connections"] if c["map"] == RID)
    back["offset"] = -25
    m["warp_events"] = [
        warp(95, y, "MAP_VIOLET_CITY_WEST_GATE", i) for y, i in ((22, 3), (23, 5))
    ]
    m["warp_events"].extend(
        [
            warp(22, 14, WID, 0),
            warp(22, 13, WID, 2),
            warp(78, 28, SID, 0),
            warp(79, 28, SID, 0),
            warp(26, 31, "MAP_JOHTO_ROUTE35", 0),
            warp(27, 31, "MAP_JOHTO_ROUTE35", 1),
        ]
    )
    m["coord_events"] = []
    m["object_events"][0].update(x=83, y=21)
    m["object_events"].append(visitor(30, 9, "ROUTE37_APRICORN_BLUE", "Route36_Apricorn"))
    say("Route36_Apricorn", "A Blue Apricorn tree grows here.")
    m["bg_events"][0].update(x=25, y=11)
    m["bg_events"].extend(
        [
            dict(m["bg_events"][0], x=75, y=24, script="Route36_AlphSign"),
            dict(m["bg_events"][0], x=89, y=20, script="Route36_VioletSign"),
        ]
    )
    say("Route36_AlphSign", "RUINS OF ALPH. South through the gatehouse.", "SIGN")
    say("Route36_VioletSign", "VIOLET CITY. East through the gatehouse.", "SIGN")

    # Preserve all existing Park–35 services and its southern road until the
    # separate three-way HGSS entrance is installed. Convert the already open
    # three-cell east edge of the park to the staffed National Park gate.
    park = maps["NationalPark"]
    assert not park["warp_events"]
    park["connections"] = [c for c in park["connections"] if c["map"] != RID]
    for i, idx in enumerate((3, 1, 5)):
        x, y = 39, 19 + i
        park["warp_events"].append(warp(x, y, WID, idx))
        tile = tiles["NationalPark"][y * 40 + x]
        assert not tile & 0xC00
        tiles["NationalPark"][y * 40 + x] = 0x3000 | EAST
    bylayout[park["layout"]]["primary_tileset"] = "gTileset_" + SYMBOL
    # Distinct northern spur for Route 36. Keep Route 35's existing park path
    # at columns 13..15 available while upgrading both cities' neighbors.
    r35 = maps["JohtoRoute35"]
    assert not r35["warp_events"]
    for y in range(5):
        for x in (23, 24):
            tiles["JohtoRoute35"][y * 28 + x] = 0x3000 | (NORTH if y == 0 else 0x121)
    r35["warp_events"] = [warp(23, 0, RID, 6), warp(24, 0, RID, 7)]
    bylayout[r35["layout"]]["primary_tileset"] = "gTileset_" + SYMBOL
    assert not {EAST, WESTWARD, NORTH, DOWN}.intersection(
        t & 1023 for t in tiles["NationalPark"] if t >> 12 != 3
    )


def violet_gate(header, cells, width, stone):
    # Preserve the historic middle door ordinals. The wall profile gives the
    # existing Violet gate three adjacent traversable edge cells on each side.
    assert [(w["x"], w["y"]) for w in header["warp_events"]] == [(10, 7), (1, 7)]
    header["warp_events"].extend(
        [
            warp(10, 6, "MAP_VIOLET_CITY", 9),
            warp(1, 6, RID, 0),
            warp(10, 8, "MAP_VIOLET_CITY", 10),
            warp(1, 8, RID, 1),
        ]
    )
    for w in header["warp_events"]:
        cells[w["y"] * width + w["x"]] = 0x3000 | stone
