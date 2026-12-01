#!/usr/bin/env python3
"""Reconstruct Route 32 from HGSS permissions and H&S Emerald-format artwork."""

from collections import deque
from pathlib import Path
import argparse
import json
import tempfile

from stage_hns_route32 import ROOT, SOURCE, pack, words
from stage_hns_route32_violet_seam import stage

WIDTH, HEIGHT, NORTH_APRON = 32, 160, 7
ROUTE = "JohtoRoute32"
NEW_LAYOUT = "LAYOUT_HGSS_JOHTO_ROUTE32"
ART = "data/tilesets/primary/hgss_route32"
LAYOUT = "data/layouts/HgssJohtoRoute32"
SOURCE_GRID = "crossroads/hgss/canonical_events/johto-outdoor-geometry.json"
DRY = 0x3000
BLOCKED = 0x400
WATER = 0x1000
TALL_TREE = 0x8006
CLIFF = 0x8000
SEA = 0x15
GATE_RETURN = ((6, 5), (6, 6))
CENTER_DOOR = (20, 130)
CAVE_DOOR = (14, 142)


def load_permissions():
    ref = json.loads((ROOT / SOURCE_GRID).read_text())["areas"]["MAP_ROUTE_32"]
    assert ref["dimensions"] == [WIDTH, HEIGHT]
    assert [(w["x"], w["y"]) for w in ref["warps"]] == [
        *GATE_RETURN,
        CAVE_DOOR,
        CENTER_DOOR,
    ]
    cells = sorted(ref["cells"], key=lambda c: (c["y"], c["x"]))
    assert [(c["x"], c["y"]) for c in cells] == [(0, y) for y in range(5)]
    return [v for cell in cells for v in cell["permissions"]]


def public_component(permissions):
    # The final matrix row contains pieces of a different landmass. Keep only
    # this route's walking/Surf components, including its one-way ledges.
    reachable = {(14, 0)}
    queue = deque(reachable)
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not 0 <= xx < WIDTH or not 0 <= yy < HEIGHT or (xx, yy) in reachable:
                continue
            if permissions[yy * WIDTH + xx] in (CLIFF, TALL_TREE):
                continue
            reachable.add((xx, yy))
            queue.append((xx, yy))
    return reachable


def terrain(p, directory):
    """Keep each reference tile class, independently of donor proportions."""
    mapping = {
        int(k): v
        for k, v in json.loads((directory / "mapping.json").read_text())[
            "metatiles"
        ].items()
    }
    meta = words(directory / "metatiles.bin")
    attr = words(directory / "metatile_attributes.bin")
    occupied = set(mapping.values()) | {1, 198, 468, 469, 476, 477, 511}
    spare = iter(i for i in range(512) if i not in occupied)
    variants = {}

    def variant(mid, behavior, layer=None):
        source = mapping[mid]
        target = (attr[source] & 0xFF00) | behavior
        if layer is not None:
            target = (target & 0x0FFF) | (layer << 12)
        if target == attr[source]:
            return source
        key = (source, target)
        if key not in variants:
            idx = next(spare)
            meta[idx * 8 : idx * 8 + 8] = meta[source * 8 : source * 8 + 8]
            attr[idx] = target
            variants[key] = idx
        return variants[key]

    def at(x, y):
        return p[y * WIDTH + x] if 0 <= x < WIDTH and 0 <= y < HEIGHT else CLIFF

    public = public_component(p)

    def fishing_pier(x, y):
        return x >= 13 and 72 <= y <= 104 and at(x, y) in (1536, 3328)

    # Donor pool boulders straddle four donor cells. The rocky HGSS shore
    # often has single isolated permission cells. Bring the four inner 8px
    # boulder quadrants together over one water metatile so each solid rock
    # is recognizable even at a single-cell bend.
    rock = next(spare)
    meta[rock * 8 : rock * 8 + 4] = meta[mapping[299] * 8 : mapping[299] * 8 + 4]
    meta[rock * 8 + 4 : rock * 8 + 8] = [
        meta[mapping[mid] * 8 + 4 + q]
        for mid, q in ((272, 3), (273, 2), (280, 1), (281, 0))
    ]
    attr[rock] = 0x1000

    def project(x, y):
        v = at(x, y)
        if v == TALL_TREE:
            # DS forest permissions have odd contour widths. Form two-column
            # trunks wherever both cells exist. Use a whole shrub at the edges
            # instead of leaving a severed half of a pine against open grass.
            left = x - x % 2

            def pair(row):
                return at(left, row) == TALL_TREE and at(left + 1, row) == TALL_TREE

            if not pair(y):
                return BLOCKED | mapping[5]
            top = bottom = y
            while pair(top - 1):
                top -= 1
            while pair(bottom + 1):
                bottom += 1
            if bottom - top < 2:
                return BLOCKED | mapping[5]
            if y == top:
                mid = 14
            elif y == bottom:
                mid = 34
            elif (y - top) % 2:
                mid = 26
            else:
                mid = 20
            return BLOCKED | mapping[mid + x % 2]
        if v == CLIFF or ((x, y) not in public and v != SEA):
            # The rocks punctuating the fishing pool emerge through the water.
            # Distinguish them from the long, dry western cliff bank.
            if 23 <= x <= 31 and 68 <= y <= 104 and at(x, y) == CLIFF:
                sea_neighbors = [
                    (ax, ay)
                    for ax, ay in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if at(ax, ay) == SEA
                ]
                if sea_neighbors:
                    return BLOCKED | rock
            face = lambda ax, ay: at(ax, ay) not in (CLIFF, TALL_TREE)
            if face(x, y + 1):
                mid = 121
            elif face(x, y - 1):
                mid = 105
            elif face(x + 1, y):
                mid = 114
            elif face(x - 1, y):
                mid = 112
            else:
                mid = 113
            if face(x, y + 1) and face(x - 1, y):
                mid = 120
            if face(x, y + 1) and face(x + 1, y):
                mid = 122
            return BLOCKED | mapping[mid]
        if v == SEA:
            # A pier's underside casts a shadow. The open fishing pool has
            # continuous water under its rock islands and eastern coastline.
            if fishing_pier(x, y - 1):
                mid = 461 if not fishing_pier(x - 1, y - 1) else 462
            elif x < 23 and at(x, y - 1) != SEA and not fishing_pier(x, y - 1):
                mid = 291
            elif x < 23 and at(x - 1, y) == CLIFF:
                mid = 298
            else:
                mid = 299
            return WATER | variant(mid, 0x15, 1)
        if v in (0x8038, 0x803B, 0x803E):
            behavior, mid = {
                0x8038: (0x38, 132),
                0x803B: (0x3B, 65),
                0x803E: (0x3B, 65),
            }[v]
            return BLOCKED | variant(mid, behavior)
        if v == 2:
            return DRY | variant(13, 2)
        if fishing_pier(x, y):
            left = not fishing_pier(x - 1, y)
            right = not fishing_pier(x + 1, y)
            if not fishing_pier(x, y - 1):
                mid = 445 if left else 447 if right else 446
            else:
                mid = 453 if left else 455 if right else 454
            return DRY | variant(mid, 0, 1)
        if v in (1536, 3328):
            # The two accessible terraces are joined by stone steps. A pier
            # is only present on the eastern route across the fishing pool.
            return DRY | variant(137 if at(x, y - 1) not in (1536, 3328) else 145, 0, 1)
        if v == 0:
            to_grass = lambda ax, ay: at(ax, ay) in (2, 1024)
            north, south = to_grass(x, y - 1), to_grass(x, y + 1)
            west, east = to_grass(x - 1, y), to_grass(x + 1, y)
            if north:
                mid = 211 if west else 213 if east else 212
            elif south:
                mid = 258 if west else 260 if east else 259
            else:
                mid = 219 if west else 221 if east else 220
            return DRY | variant(mid, 0, 1)
        if v in (1024, 1645, 110, 32873):
            return DRY | variant((0, 1, 8, 9)[(x % 2) + 2 * (y % 2)], 0, 1)
        raise ValueError(f"Unhandled HGSS permission at {(x,y)}: {v:#06x}")

    data = [project(x, y) for y in range(HEIGHT) for x in range(WIDTH)]
    donor = words(SOURCE / "data/layouts/Route32_hns/map.bin")

    def put(x, y, cell):
        data[y * WIDTH + x] = cell

    def stamp(dx, dy, sx, sy, w, h):
        for j in range(h):
            for i in range(w):
                mid = donor[(sy + j) * 42 + sx + i] & 1023
                put(dx + i, dy + j, BLOCKED | mapping[mid])

    # The original H&S gate stands partly outside our matrix. Its right-hand
    # portal faces west from the road at both HGSS gate coordinates.
    # The seven-by-six solid rectangle in the DS permissions is the
    # gatehouse itself. Extend the donor roof and facade across all of it.
    # Treating its unused rows as generic cliff puts the building on rock.
    for y, donor_y in enumerate((0, 0, 1, 1, 1, 2, 3), start=2):
        stamp(0, y, 7, donor_y, 6, 1)
    for x, y in GATE_RETURN:
        put(x, y, DRY | variant(316, 0x63, 1))
    stamp(18, 127, 23, 81, 5, 4)
    put(*CENTER_DOOR, DRY | variant(98, 0x60, 1))
    stamp(13, 141, 16, 90, 3, 2)
    put(*CAVE_DOOR, DRY | variant(169, 0x60, 1))
    for x, y in ((15, 3), (21, 12), (19, 149)):
        put(x, y, BLOCKED | mapping[2])

    # The rail crossing is overhead throughout its length. Water and walking
    # corridors underneath retain their distinct elevation and behavior.
    # The three HGSS angler positions are south of the rail deck. The DS
    # screenshot puts its five-tile span above the westward fishing platform.
    for y in range(79, 84):
        for x in range(WIDTH):
            original = data[y * WIDTH + x]
            donor_mid = donor[(49 + y - 79) * 42 + (x + 6)] & 1023
            behavior = 0x15 if at(x, y) == SEA else 0
            put(x, y, (original & 0xFC00) | variant(donor_mid, behavior))
    apron = words(directory / "map.bin")[: 36 * NORTH_APRON]
    apron = [apron[y * 36 + x] for y in range(NORTH_APRON) for x in range(WIDTH)]
    return apron + data, meta, attr


def generate(write):
    with tempfile.TemporaryDirectory(prefix="route32-") as tmp:
        d = Path(tmp)
        stage(d)
        cells, metatiles, attrs = terrain(load_permissions(), d)
        write(LAYOUT + "/map.bin", pack(cells))
        write(
            LAYOUT + "/border.bin",
            pack(
                [
                    BLOCKED
                    | int(
                        json.loads((d / "mapping.json").read_text())["metatiles"]["20"]
                    )
                ]
                * 4
            ),
        )
        for name in ("tiles.png", "metatiles.bin", "metatile_attributes.bin"):
            content = (
                (d / name).read_bytes()
                if name == "tiles.png"
                else pack(metatiles if name == "metatiles.bin" else attrs)
            )
            write(ART + "/" + name, content)
        for n in range(16):
            write(
                f"{ART}/palettes/{n:02}.pal", (d / f"palette-{n:02}.pal").read_bytes()
            )
        return cells, attrs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    assert out != ROOT and ROOT not in out.parents and not out.exists()

    def write(path, value):
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value)

    generate(write)


def register_tilesets(write):
    from tileset_registration import upsert

    name = "HgssRoute32"
    pointers = f".tiles=gTilesetTiles_{name}, .palettes=gTilesetPalettes_{name}, .metatiles=gMetatiles_{name}, .metatileAttributes=gMetatileAttributes_{name}, .callback=NULL"
    fragments = {
        "src/data/tilesets/graphics.h": f'const u32 gTilesetTiles_{name}[] = INCGFX_U32("{ART}/tiles.png", ".4bpp.fastSmol");\nconst u16 gTilesetPalettes_{name}[][16] = {{\n'
        + "".join(
            f'    INCGFX_U16("{ART}/palettes/{i:02}.pal", ".gbapal"),\n'
            for i in range(16)
        )
        + "};",
        "src/data/tilesets/metatiles.h": f'const u16 gMetatiles_{name}[] = INCBIN_U16("{ART}/metatiles.bin");\nconst u16 gMetatileAttributes_{name}[] = INCBIN_U16("{ART}/metatile_attributes.bin");',
        "src/data/tilesets/headers.h": "\n".join(
            f"const struct Tileset gTileset_{name}{suffix} = {{ .isCompressed=TRUE, .isSecondary={secondary}, {pointers} }};"
            for suffix, secondary in [("", "FALSE"), ("Secondary", "TRUE")]
        ),
        "include/tilesets.h": f"extern const struct Tileset gTileset_{name};\nextern const struct Tileset gTileset_{name}Secondary;",
    }
    for file, body in fragments.items():
        begin, end = "// BEGIN HGSS ROUTE32 LANDSCAPE", "// END HGSS ROUTE32 LANDSCAPE"
        section = f"{begin}\n#if !IS_FRLG\n{body}\n#endif\n{end}"
        write(
            file,
            upsert(
                (ROOT / file).read_text(),
                begin,
                end,
                section,
                externs=file == "include/tilesets.h",
            ),
        )


def room_headers():
    from build_hgss_route32_center import center_maps
    from build_hgss_route32_gate import gate_map, GATE

    rooms = center_maps([3])
    rooms[GATE] = gate_map((1, 2), (3, 4, 5))
    return rooms


def append_rooms(plans):
    for name in room_headers():
        if not any(p["name"] == name for p in plans):
            plans.append(
                dict(
                    name=name,
                    kind="route32_room",
                    parent=ROUTE,
                    cluster="west",
                    status="runtime-review-pending",
                )
            )


def install_route(maps, tiles, sizes, layouts, bylayout, services, write):
    from build_hgss_route32_center import FIRST_ID, center_heal, warp
    from build_hgss_route32_gate import GATE_ID

    register_tilesets(write)
    data, attrs = generate(write)
    header = maps[ROUTE]
    assert (
        len(header["warp_events"]) == 1
        and header["warp_events"][0]["dest_map"] == "MAP_UNION_CAVE_1_F"
    )
    header["warp_events"][0].update(x=CAVE_DOOR[0], y=CAVE_DOOR[1] + NORTH_APRON)
    header["warp_events"].extend(
        [
            warp(6, 5 + NORTH_APRON, GATE_ID, 2),
            warp(6, 6 + NORTH_APRON, GATE_ID, 0),
            warp(20, 130 + NORTH_APRON, FIRST_ID, 0),
        ]
    )
    header["layout"] = NEW_LAYOUT
    header["connections"] = [
        e for e in header["connections"] if e["map"] == "MAP_VIOLET_CITY"
    ]
    header["object_events"][0].update(
        x=20, y=118, movement_type="MOVEMENT_TYPE_FACE_DOWN"
    )
    # Reuse the existing engine actions and temporary flags assigned to
    # destructible terrain. The original Black Ledger resident keeps local ID 1.
    from build_hgss_route32_center import visitor

    tree = visitor(14, 32 + NORTH_APRON, "CUTTABLE_TREE", "Route32_CutTree")
    rock = visitor(23, 151 + NORTH_APRON, "BREAKABLE_ROCK", "Route32_SmashRock")
    tree["flag"], rock["flag"] = "FLAG_TEMP_12", "FLAG_TEMP_11"
    header["object_events"].extend((tree, rock))
    write("data/maps/JohtoRoute32/scripts.inc", ROUTE_SCRIPTS)
    header["bg_events"][0].update(x=15, y=3 + NORTH_APRON)
    header["bg_events"][1].update(x=19, y=149 + NORTH_APRON)
    header["bg_events"].append(dict(header["bg_events"][0], x=21, y=12 + NORTH_APRON))
    width, height = WIDTH, HEIGHT + NORTH_APRON
    entry = dict(
        id=NEW_LAYOUT,
        name="HgssJohtoRoute32_Layout",
        width=width,
        height=height,
        primary_tileset="gTileset_HgssRoute32",
        secondary_tileset="gTileset_HgssRoute32Secondary",
        border_filepath=LAYOUT + "/border.bin",
        blockdata_filepath=LAYOUT + "/map.bin",
        layout_version="emerald",
    )
    if NEW_LAYOUT not in bylayout:
        layouts.append(entry)
        bylayout[NEW_LAYOUT] = entry
    else:
        assert bylayout[NEW_LAYOUT] == entry
    sizes[ROUTE] = (width, height)
    tiles[ROUTE] = data
    services.append(center_heal(CENTER_DOOR[0], CENTER_DOOR[1] + NORTH_APRON))
    occupied = {
        (e["x"], e["y"])
        for k in ("object_events", "warp_events", "bg_events")
        for e in header[k]
    }
    mask = build_continue_mask(data, attrs, width, height, occupied)
    write(LAYOUT + "/safe_continue.bin", bytes(mask))


ROUTE_SCRIPTS = """JohtoRoute32_MapScripts::
    .byte 0

Route32_CutTree::
    goto EventScript_CutTree

Route32_SmashRock::
    goto EventScript_RockSmash
"""


def build_continue_mask(data, attrs, width, height, occupied):
    """Limit dry recovery to the component reachable on foot from Violet."""
    from johto_movement import next_position

    def behavior(x, y):
        return (
            attrs[data[y * width + x] & 1023] & 255
            if 0 <= x < width and 0 <= y < height
            else 0
        )

    queue = deque([(14, 0)])
    seen = set(queue)
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dest = next_position(x, y, dx, dy, behavior)
            if dest is None or dest in seen or dest in occupied:
                continue
            xx, yy = dest
            if not (0 <= xx < width and 0 <= yy < height):
                continue
            v = data[yy * width + xx]
            if v & 0xC00 or v >> 12 != 3:
                continue
            seen.add(dest)
            queue.append(dest)
    for target in ((7, 12), (7, 13), (14, 150), (20, 138), (20, 117)):
        assert target in seen, ("Route32 dry access", target)
    return [
        (
            0
            if v & 0xC00 or (i % width, i // width) in occupied
            else 2 if v >> 12 == 1 else 5 if (i % width, i // width) in seen else 1
        )
        for i, v in enumerate(data)
    ]
