"""Translate the HGSS north/south gatehouse from its real room and H&S furnishings."""

import io
import json
import hashlib
from PIL import Image
from build_hgss_route31_assets import ROOT, colors, shorts, pack
from hgss_room_projection import project
from tileset_registration import upsert

NAME = "JohtoRoute29_Route46Gate"
MAP_ID = "MAP_JOHTO_ROUTE29_ROUTE46_GATE"
SOURCE = ROOT / "crossroads/donor/hns-route29-gate"
PARENT = "JohtoRoute29"
PRIMARY = (
    ROOT / "crossroads/donor/hns-charcoal-kiln/data/tilesets/primary/johto_building_hns"
)
SECONDARY = SOURCE / "data/tilesets/secondary/gate_standard_hns"
ART_PATH = "data/tilesets/primary/johto_route29_gate"
SYMBOL = "JohtoRoute29Gate"


def append(plans):
    if not any(p["name"] == NAME for p in plans):
        plans.append(
            dict(
                name=NAME,
                parent=PARENT,
                kind="hgss",
                cluster="west",
                status="runtime-review-pending",
            )
        )


def pack_room(donor, write):
    """Assign the actual colored pieces of seven donor banks to ≤6 available banks."""
    folders = [PRIMARY, SECONDARY]
    sheets = [Image.open(f / "tiles.png") for f in folders]
    metatiles = [shorts(f / "metatiles.bin") for f in folders]
    palettes = [colors(folders[i >= 7] / "palettes" / f"{i:02}.pal") for i in range(13)]
    indices = sorted({v & 1023 for v in donor})
    refs = {}
    for index in indices:
        group, offset = divmod(index, 640)
        refs[index] = metatiles[group][offset * 8 : (offset + 1) * 8]
    pixels = {}
    for ref in {r for ids in refs.values() for r in ids}:
        group, slot = divmod(ref & 1023, 640)
        x, y = slot % 16 * 8, slot // 16 * 8
        offsets = sheets[group].crop((x, y, x + 8, y + 8)).tobytes()
        pixels[ref] = tuple(palettes[ref >> 12][i] if i else -1 for i in offsets)
    used = {frozenset(c for c in tile if c >= 0) for tile in pixels.values()}
    banks = []
    for subset in sorted(used, key=lambda s: (-len(s), sorted(s))):
        options = [
            (len(subset - b), i) for i, b in enumerate(banks) if len(subset | b) <= 15
        ]
        if options:
            banks[min(options)[1]].update(subset)
        else:
            banks.append(set(subset))
    banks = [sorted(b) for b in banks]
    assert len(banks) <= 6
    sheet = Image.new("P", (128, 128))
    sheet.putpalette(sheets[0].getpalette())
    # BG0 fills unused window cells with character zero. Keep it transparent.
    slots = {bytes(64): 0}

    def convert(ref):
        tile = pixels[ref]
        bank = next(
            i for i, b in enumerate(banks) if all(c < 0 or c in b for c in tile)
        )
        remap = bytes(0 if c < 0 else banks[bank].index(c) + 1 for c in tile)
        if remap not in slots:
            slot = len(slots)
            slots[remap] = slot
            sheet.paste(
                Image.frombytes("P", (8, 8), remap), (slot % 16 * 8, slot // 16 * 8)
            )
        return slots[remap] | (ref & 0xC00) | (bank << 12)

    compiled = [convert(ref) for k in indices for ref in refs[k]]
    assert len(slots) <= 256
    attrs = [0x1000 for _ in indices]
    for k, behavior in [(0x291, 0x60), (0x2C6, 0x65), (0x28D, 0x80)]:
        attrs[indices.index(k)] |= behavior
    write(ART_PATH + "/metatiles.bin", pack(compiled))
    write(ART_PATH + "/metatile_attributes.bin", pack(attrs))
    buf = io.BytesIO()
    sheet.save(buf, format="PNG")
    write(ART_PATH + "/tiles.png", buf.getvalue())
    for i in range(16):
        b = ([0] + banks[i]) if i < len(banks) else []
        lines = [
            f"{(v&31)*8} {((v>>5)&31)*8} {((v>>10)&31)*8}"
            for v in b + [0] * (16 - len(b))
        ]
        write(
            ART_PATH + f"/palettes/{i:02}.pal",
            ("JASC-PAL\r\n0100\r\n16\r\n" + "\r\n".join(lines) + "\r\n").encode(),
        )
    blocks = {
        "graphics": f'const u32 gTilesetTiles_{SYMBOL}[] = INCGFX_U32("{ART_PATH}/tiles.png", ".4bpp.fastSmol");\n'
        f"const u16 gTilesetPalettes_{SYMBOL}[][16] = {{\n"
        + "".join(
            f'    INCGFX_U16("{ART_PATH}/palettes/{i:02}.pal", ".gbapal"),\n'
            for i in range(16)
        )
        + "};",
        "metatiles": f'const u16 gMetatiles_{SYMBOL}[] = INCBIN_U16("{ART_PATH}/metatiles.bin");\nconst u16 gMetatileAttributes_{SYMBOL}[] = INCBIN_U16("{ART_PATH}/metatile_attributes.bin");',
        "headers": f"const struct Tileset gTileset_{SYMBOL} = {{ .isCompressed=TRUE, .isSecondary=FALSE, .tiles=gTilesetTiles_{SYMBOL}, .palettes=gTilesetPalettes_{SYMBOL}, .metatiles=gMetatiles_{SYMBOL}, .metatileAttributes=gMetatileAttributes_{SYMBOL}, .callback=NULL }};",
        "externs": f"extern const struct Tileset gTileset_{SYMBOL};",
    }
    for kind, body in blocks.items():
        path = (
            "include/tilesets.h" if kind == "externs" else f"src/data/tilesets/{kind}.h"
        )
        begin, end = "// BEGIN JOHTO ROUTE 29 GATE", "// END JOHTO ROUTE 29 GATE"
        write(
            path,
            upsert(
                (ROOT / path).read_text(),
                begin,
                end,
                begin + "\n#if !IS_FRLG\n" + body + "\n#endif\n" + end,
                externs=kind == "externs",
            ),
        )
    return indices


def portal(x, y, map_id, index):
    return dict(x=x, y=y, elevation=0, dest_map=map_id, dest_warp_id=str(index))


def stage(write):
    for file, expected in json.loads(
        (SOURCE / "source-sha256.json").read_text()
    ).items():
        assert (
            hashlib.sha256((SOURCE / file).read_bytes()).hexdigest() == expected
        ), file
    donor = shorts(SOURCE / "data/layouts/Gate_Route29_Route46_hns/map.bin")
    ids = pack_room(donor, write)
    reference = json.loads(
        (
            ROOT / "crossroads/hgss/canonical_events/route29-gate-geometry.json"
        ).read_text()
    )
    geometry = project("MAP_ROUTE_29_ROUTE_46_GATEHOUSE", facts=reference)
    w, h = geometry["width"], geometry["height"]
    assert (w, h) == (11, 14)
    # Preserve a complete centered carpet, the north-facing doorway and the
    # staffed counter. Four HGSS column bases delimit the public aisle.
    # The pots occupy both cells of each stack. At x=1 the floors between
    # those pots and the walls are decorative pockets without a public exit.
    blocked_furnishings = {
        (2, 4), (9, 4), (2, 11), (9, 11), (1, 4), (1, 11)
    }
    walkable = geometry["walkable"] - blocked_furnishings
    cells = []
    for y in range(h):
        for x in range(w):
            sy = [0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 7, 8, 9, 10][y]
            tile = donor[sy * 15 + x + 2] & 1023
            if y == 0 or (y >= 13 and x not in (4, 5, 6)):
                tile = 8
            if y in (3, 4, 11, 12) and x in (2, 9):
                tile = 0x2E8 if y in (3, 11) else 0x2F0
            if y in (5, 6, 7, 8, 9, 10) and x in (1, 2):
                tile = 0x28D if x == 2 else 0x283
            cells.append(
                (0x3000 if (x, y) in walkable else 0x400) | ids.index(tile)
            )
    assert (cells[2 * w + 5] & 1023) == ids.index(0x291)
    assert (cells[12 * w + 5] & 1023) == ids.index(0x2C6)
    actors = []
    for gfx, x, y, face, suffix in [
        ("POLICEMAN", 1, 8, "RIGHT", "Guard"),
        ("YOUNGSTER", 7, 6, "DOWN", "Hiker"),
    ]:
        actors.append(
            dict(
                graphics_id="OBJ_EVENT_GFX_" + gfx,
                x=x,
                y=y,
                elevation=3,
                movement_type="MOVEMENT_TYPE_FACE_" + face,
                movement_range_x=0,
                movement_range_y=0,
                trainer_type="TRAINER_TYPE_NONE",
                trainer_sight_or_berry_tree_id="0",
                script="HgssRoute29Gate_" + suffix,
                flag="0",
            )
        )
    m = dict(
        id=MAP_ID,
        name=NAME,
        layout="LAYOUT_JOHTO_ROUTE29_ROUTE46_GATE",
        music="MUS_LILYCOVE",
        region="REGION_HOENN",
        region_map_section="MAPSEC_JOHTO_ROUTE_29",
        requires_flash=False,
        weather="WEATHER_NONE",
        map_type="MAP_TYPE_INDOOR",
        allow_cycling=False,
        allow_escaping=False,
        allow_running=True,
        show_map_name=False,
        battle_scene="MAP_BATTLE_SCENE_NORMAL",
        connections=None,
        object_events=actors,
        coord_events=[],
        bg_events=[],
        warp_events=[
            portal(5, 12, "MAP_JOHTO_ROUTE29", 0),
            portal(5, 2, "MAP_JOHTO_ROUTE46", 1),
        ],
    )
    folder = "data/layouts/" + NAME
    layout = dict(
        id=m["layout"],
        name=NAME + "_Layout",
        width=w,
        height=h,
        primary_tileset="gTileset_" + SYMBOL,
        secondary_tileset="gTileset_GenericBuilding",
        border_filepath=folder + "/border.bin",
        blockdata_filepath=folder + "/map.bin",
        layout_version="emerald",
    )
    write(layout["border_filepath"], pack([0x400 | ids.index(8)] * 4))
    write(layout["blockdata_filepath"], pack(cells))
    write(f"data/maps/{NAME}/map.json", json.dumps(m, indent=2) + "\n")
    scripts = NAME + "_MapScripts::\n    .byte 0\n"
    for label, text in [
        ("Guard", "The northern door leads to ROUTE 46.\\nROUTE 29 is to the south."),
        (
            "Hiker",
            "The ledges are easier to climb down\\nthan up. I take the long way home.",
        ),
    ]:
        s = "HgssRoute29Gate_" + label
        scripts += f'\n{s}::\n    msgbox {s}_Text, MSGBOX_NPC\n    end\n{s}_Text:\n    .string "{text}$"\n'
    write(f"data/maps/{NAME}/scripts.inc", scripts)
    return {NAME: (m, layout, cells)}
