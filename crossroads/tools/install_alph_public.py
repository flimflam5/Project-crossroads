"""Install the HGSS public Ruins after both of its real gatehouses have been registered."""

from pathlib import Path
from compile_alph_public_outdoor import compile_scene, pack
from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
LAYOUT = "LAYOUT_HGSS_RUINS_ALPH_WORLD"
ART = "data/tilesets/primary/alph_public_hgss"
FOLDER = "data/layouts/HgssRuinsAlphWorld"


def install(m, prior, write, read):
    old = m["warp_events"]
    # Live maps already carry the two west chamber doors. Regeneration starts
    # from either the nine-warp checkpoint or the current eleven-warp header.
    assert len(old) in (9, 11)
    assert [(e["x"], e["y"], e["dest_map"], e["dest_warp_id"]) for e in old[7:9]] == [
        (14, 5, "MAP_JOHTO_ROUTE36_ALPH_GATE", "1"),
        (15, 5, "MAP_JOHTO_ROUTE36_ALPH_GATE", "1"),
    ]
    v = compile_scene()
    layout = dict(
        prior,
        id=LAYOUT,
        name="HgssRuinsAlphWorld_Layout",
        width=v["width"],
        height=v["height"],
        primary_tileset="gTileset_AlphWorld",
        secondary_tileset="gTileset_AlphWorldSecondary",
        blockdata_filepath=FOLDER + "/map.bin",
        border_filepath=FOLDER + "/border.bin",
    )
    write(FOLDER + "/map.bin", pack(v["tiles"]))
    write(
        FOLDER + "/border.bin",
        pack(
            [
                0x400 | (v["tiles"][y * v["width"] + x] & 1023)
                for y in (1, 2)
                for x in (32, 33)
            ]
        ),
    )
    # West chamber leaves reuse metatile 73. Mark it as a non-animated door
    # and keep those two recovery cells safe, matching the north/south doors.
    attrs = list(v["attrs"])
    attrs[73] = (attrs[73] & ~0xFF) | 0x60
    mask = bytearray(v["mask"])
    mask[53 * v["width"] + 9] = 0
    mask[33 * v["width"] + 9] = 0
    write(FOLDER + "/continue.bin", bytes(mask))
    write(ART + "/metatiles.bin", pack(v["meta"]))
    write(ART + "/metatile_attributes.bin", pack(attrs))
    write(ART + "/tiles.png", v["art"])
    for k, pal in enumerate(v["palettes"]):
        write(ART + f"/palettes/{k:02}.pal", pal)
    write(ART + "/water_frames.bin", v["animation"])
    write(
        "include/constants/alph_water_animation.h",
        f"#define ALPH_WATER_FIRST_CHAR {v['water_tile']}\n",
    )
    pointers = ".tiles=gTilesetTiles_AlphWorld, .palettes=gTilesetPalettes_AlphWorld, .metatiles=gMetatiles_AlphWorld, .metatileAttributes=gMetatileAttributes_AlphWorld"
    specs = {
        "src/data/tilesets/graphics.h": f'const u32 gTilesetTiles_AlphWorld[] = INCGFX_U32("{ART}/tiles.png", ".4bpp.fastSmol");\nconst u16 gTilesetPalettes_AlphWorld[][16] = {{\n'
        + "".join(
            f'    INCGFX_U16("{ART}/palettes/{i:02}.pal", ".gbapal"),\n'
            for i in range(16)
        )
        + "};",
        "src/data/tilesets/metatiles.h": f'const u16 gMetatiles_AlphWorld[] = INCBIN_U16("{ART}/metatiles.bin");\nconst u16 gMetatileAttributes_AlphWorld[] = INCBIN_U16("{ART}/metatile_attributes.bin");',
        "src/data/tilesets/headers.h": f"const struct Tileset gTileset_AlphWorld = {{ .isCompressed=TRUE, .isSecondary=FALSE, {pointers}, .callback=InitTilesetAnim_AlphWorld }};\nconst struct Tileset gTileset_AlphWorldSecondary = {{ .isCompressed=TRUE, .isSecondary=TRUE, {pointers}, .callback=NULL }};",
        "include/tilesets.h": "extern const struct Tileset gTileset_AlphWorld;\nextern const struct Tileset gTileset_AlphWorldSecondary;",
    }
    for path, lines in specs.items():
        begin, end = "// BEGIN ALPH WORLD", "// END ALPH WORLD"
        write(
            path,
            upsert(
                read(path),
                begin,
                end,
                begin + "\n#if !IS_FRLG\n" + lines + "\n#endif\n" + end,
                externs=path.startswith("include/"),
            ),
        )
    m["layout"] = LAYOUT
    for event, (x, y) in zip(
        old[:7], [(20, 10), (20, 53), (14, 28), (31, 36), (31, 37), (31, 38), (25, 29)]
    ):
        event.update(x=x, y=y)
    old[0].update(dest_map="MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER", dest_warp_id="0")
    old[1].update(dest_map="MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER", dest_warp_id="0")
    if len(old) == 9:
        old.append(dict(old[2], x=15))
    elif old[9]["x"] != 15:
        old.insert(9, dict(old[2], x=15))
    west = {(e["x"], e["y"]): e for e in old}
    if (9, 53) not in west:
        old.append(dict(x=9, y=53, elevation=0, dest_map="MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER", dest_warp_id="0"))
    if (9, 33) not in west:
        old.append(dict(x=9, y=33, elevation=0, dest_map="MAP_RUINS_OF_ALPH_NORTHWEST_CHAMBER", dest_warp_id="0"))
    assert [e["dest_map"] for e in old[3:6]] == ["MAP_JOHTO_ROUTE32_ALPH_GATE"] * 3
    assert m["object_events"][0]["script"] == "Johto_RuinsOfAlph_Resident"
    m["object_events"][0].update(x=19, y=28)
    m["bg_events"] = []
    scripts = "RuinsOfAlph_MapScripts::\n    .byte 0\n"
    signs = [
        (
            "Welcome",
            13,
            10,
            "RUINS OF ALPH\\pVisitors interested in archaeology\\nare welcome.",
        ),
        ("Hall", 13, 30, "A mysterious hall lies ahead.\\nWatch your step."),
        ("Center", 24, 31, "RUINS RESEARCH CENTER"),
        (
            "Explore",
            27,
            36,
            "RUINS OF ALPH\\pExplore the ruins and learn about\\nancient fossils.",
        ),
    ]
    for name, x, y, text in signs:
        label = "RuinsOfAlph_Sign" + name
        m["bg_events"].append(
            dict(
                type="sign",
                x=x,
                y=y,
                elevation=0,
                player_facing_dir="BG_EVENT_PLAYER_FACING_ANY",
                script=label,
            )
        )
        scripts += f'\n{label}::\n    msgbox {label}_Text, MSGBOX_SIGN\n    end\n{label}_Text:\n    .string "{text}$"\n'
    write("data/maps/RuinsOfAlph/scripts.inc", scripts)
    return layout, v["tiles"]
