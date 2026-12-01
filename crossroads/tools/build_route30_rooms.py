"""Build Route 30's two houses from HGSS footprints and credited donor furniture."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json

from PIL import Image

from hgss_room_projection import project
from prepare_hns_ruins_pockets import convert, pack, words
from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'crossroads/donor/hns-route30-rooms'
PRIMARY = ROOT / 'crossroads/donor/hns-charcoal-kiln/data/tilesets/primary'
ROOMS = (
    ('JohtoRoute30_ApricornHouse', 'APRICORN_HOUSE', 'Route30_House_hns', 11, 10),
    ('JohtoRoute30_MrPokemonHouse', 'MR_POKEMON_HOUSE', 'Route30_MrPokemonsHouse_hns', 13, 10),
)
NAMES = [room[0] for room in ROOMS]


def append_rooms(plans):
    existing = {plan["name"] for plan in plans}
    for name in NAMES:
        if name not in existing:
            plans.append(dict(name=name, parent="JohtoRoute30", kind="hgss",
                              cluster="west", status="runtime-review-pending"))


def projected_art(apricorn, donor, width, height, *, donor_width=None, floor=None, table_left=3):
    """Position whole pieces of GBA furniture at their HGSS floor coordinates."""
    donor_width = donor_width or (11 if apricorn else 13)
    floor = floor if floor is not None else (169 if apricorn else 129)
    tiles = [floor] * (width * height)

    def copy_box(sx, sy, columns, rows, dx, dy):
        assert 0 <= dx <= width - columns and 0 <= dy <= height - rows
        for row in range(rows):
            for col in range(columns):
                tiles[(dy + row) * width + dx + col] = donor[(sy + row) * donor_width + sx + col] & 1023

    if apricorn:
        # Rear wall, kitchen, window and cabinet; chairs flank table at (6..7,5..6).
        copy_box(0, 0, 11, 3, 0, 1)
        copy_box(table_left, 3, 6, 4, 4, 4)
        copy_box(3, 8, 3, 2, 3, 8)
    else:
        # Extend the laboratory's rear wall and shelves to its HGSS width.
        copy_box(0, 0, 5, 3, 0, 1)
        copy_box(2, 0, 4, 3, 5, 1)
        copy_box(6, 0, 5, 3, 9, 1)
        # Table at (6..7,6..7); research computers against the back wall.
        copy_box(2, 3, 5, 4, 5, 5)
        copy_box(8, 3, 2, 3, 8, 3)
        # Plants in the corners of the room, away from the door's run-out.
        for x, y in [(1, 8), (12, 8), (12, 2)]:
            copy_box(0, 7, 1, 2, x, y)
        copy_box(4, 8, 3, 2, 3, 9)
    return tiles


def register_tilesets(write, symbols, marker='ROUTE 30 HOUSES'):
    blocks = {key: [] for key in ('graphics', 'metatiles', 'headers', 'externs')}
    for sym, folder in symbols:
        blocks['graphics'].append(f'const u32 gTilesetTiles_{sym}[] = INCGFX_U32("{folder}/tiles.png", ".4bpp.fastSmol");\n'
            + f'const u16 gTilesetPalettes_{sym}[][16] = {{\n'
            + ''.join(f'    INCGFX_U16("{folder}/palettes/{i:02}.pal", ".gbapal"),\n' for i in range(16)) + '};\n')
        blocks['metatiles'].append(f'const u16 gMetatiles_{sym}[] = INCBIN_U16("{folder}/metatiles.bin");\n'
            + f'const u16 gMetatileAttributes_{sym}[] = INCBIN_U16("{folder}/metatile_attributes.bin");\n')
        blocks['headers'].append(f'const struct Tileset gTileset_{sym} = {{ .isCompressed = TRUE, .isSecondary = FALSE, '
            + f'.tiles = gTilesetTiles_{sym}, .palettes = gTilesetPalettes_{sym}, .metatiles = gMetatiles_{sym}, '
            + f'.metatileAttributes = gMetatileAttributes_{sym}, .callback = NULL }};\n')
        blocks['externs'].append(f'extern const struct Tileset gTileset_{sym};\n')
    for kind, body in blocks.items():
        file = 'include/tilesets.h' if kind == 'externs' else f'src/data/tilesets/{kind}.h'
        begin, end = '// BEGIN ' + marker, '// END ' + marker
        value = begin + '\n#if !IS_FRLG\n' + ''.join(body) + '#endif\n' + end
        write(file, upsert((ROOT / file).read_text(), begin, end, value, externs=kind == 'externs'))


def pack_room_tiles(write, name, donor, source, dw, dh, dwdata, folder, exit_id):
    old_ids = sorted({word & 1023 for word in dwdata})
    with TemporaryDirectory(prefix='route30-house-') as td:
        packed = Path(td)
        group = dict(source=donor, primary='johto_building_hns', secondary='house_lab_hns',
                     width=dw, height=dh, crops={name:(0, 0, dw, dh)})
        report = convert(group, packed, source=source, primary_root=PRIMARY,
                         secondary_root=SOURCE/"data/tilesets/secondary")
        write(folder + '/tiles.png', (packed/'tiles.png').read_bytes())
        # Black outside the room belongs on the covered layer, with tile 0
        # guaranteed transparent in the donor. An explicit blank avoids
        # treating the first packed metatile (which may be furniture) as void.
        graphics = bytearray((packed/'metatiles.bin').read_bytes())
        sheet = Image.open(packed/'tiles.png')
        blank = next(i for i in range(sheet.width * sheet.height // 64)
                     if sheet.crop((i%16*8,i//16*8,i%16*8+8,i//16*8+8)).getextrema()==(0,0))
        graphics.extend(pack([blank]*8))
        # Preserve geometry in map words. Furniture flavor behaviors from
        # the donor engine include movement overrides that do not apply.
        attrs = [0x1000 | (0x65 if old==exit_id else 0) for old in old_ids]
        void = len(attrs)
        attrs.append(0x1000)
        write(folder+'/metatiles.bin', bytes(graphics))
        write(folder+'/metatile_attributes.bin',pack(attrs))
        for i in range(16):
            bank = i if i<len(report['palette_banks']) else 0
            write(folder+f'/palettes/{i:02}.pal',(packed/f'palettes/{bank:02}.pal').read_bytes())

    return old_ids, attrs, void


def stage(write):
    refs = json.loads((ROOT / 'crossroads/hgss/canonical_events/route30-rooms-geometry.json').read_text())
    sources = json.loads((SOURCE / 'source-sha256.json').read_text())
    for path, digest in sources['files'].items():
        assert hashlib.sha256((SOURCE / 'data' / path).read_bytes()).hexdigest() == digest, path
    table = {}
    symbols = []
    for index, (name, suffix, donor, dw, dh) in enumerate(ROOMS):
        first = index == 0
        header = 'MAP_ROUTE_30_' + suffix
        mid = 'MAP_JOHTO_ROUTE30_' + suffix
        lid = 'LAYOUT_JOHTO_ROUTE30_' + suffix
        dwdata = words(SOURCE / 'data/layouts' / donor / 'map.bin')
        folder = 'data/tilesets/primary/route30_' + suffix.lower()
        sym = name.replace('_','')
        symbols.append((sym, folder))
        old_ids, attrs, void = pack_room_tiles(write, name, donor, SOURCE, dw, dh, dwdata,
                                               folder, 231 if first else 137)
        proj = project(header, facts=refs)
        width, height = (11,10) if first else (14,11)
        floors = proj['walkable']
        art = projected_art(first,dwdata,width,height)
        data = [(0x3000 if (i%width,i//width) in floors else 0x400) | old_ids.index(tile)
                for i,tile in enumerate(art)]
        # The outside columns have no floor in the source collision. Draw the
        # cutaway against black so the sides read as walls at screen edges.
        for y in range(4, height):
            for x in (0, width - 1):
                data[y * width + x] = 0x400 | void
        for x in range(width):
            data[x] = 0x400 | void
        for x in range(width):
            if x not in (3,4,5):
                data[(height-1)*width+x] = 0x400 | void
        ex,ey = refs[header]['warps'][0]['x'],refs[header]['warps'][0]['z']
        assert [(i%width,i//width) for i,v in enumerate(data) if attrs[v&1023]&255==0x65]==[(ex,ey)]
        assert {(i%width,i//width) for i,v in enumerate(data) if not v&0xc00}==floors
        resident = refs[header]['objects'][0]
        npc = dict(graphics_id='OBJ_EVENT_GFX_'+('BALDING_MAN' if first else 'GENTLEMAN'),
                   x=resident['x'], y=resident['z'], elevation=3, movement_type='MOVEMENT_TYPE_FACE_DOWN',
                   movement_range_x=0,movement_range_y=0,trainer_type='TRAINER_TYPE_NONE',
                   trainer_sight_or_berry_tree_id='0', script=name+'_Resident', flag='0')
        assert (npc['x'],npc['y']) in floors
        base=f'data/layouts/{name}'
        layout=dict(id=lid,name=name+'_Layout',width=width,height=height,primary_tileset='gTileset_'+sym,
            secondary_tileset='gTileset_WesternInteriors',border_filepath=base+'/border.bin',
            blockdata_filepath=base+'/map.bin',layout_version='emerald')
        warp=dict(x=ex,y=ey,elevation=0,dest_map='MAP_JOHTO_ROUTE30',dest_warp_id=str(index))
        m=dict(id=mid,name=name,layout=lid,music='MUS_LITTLEROOT',region='REGION_HOENN',
               region_map_section='MAPSEC_JOHTO_ROUTE_30',requires_flash=False,weather='WEATHER_NONE',
               map_type='MAP_TYPE_INDOOR',allow_cycling=False,allow_escaping=False,allow_running=True,
               show_map_name=False,battle_scene='MAP_BATTLE_SCENE_NORMAL',connections=None,
               object_events=[npc],warp_events=[warp],coord_events=[],bg_events=[])
        line = ('I sort my APRICORNS by color.\\nThe blue ones go on the left.' if first else
                'Those shelves hold my field notes.\\nPlease leave them in order.')
        scripts=(name+'_MapScripts::\n    .byte 0\n\n'+name+'_Resident::\n    msgbox '+name
                 +'_Text, MSGBOX_NPC\n    end\n\n'+name+'_Text:\n    .string "'+line+'$"\n')
        write(layout['blockdata_filepath'],pack(data))
        write(layout['border_filepath'],pack([0x400|void]*4))
        write(f'data/maps/{name}/map.json',json.dumps(m,indent=2)+'\n')
        write(f'data/maps/{name}/scripts.inc',scripts)
        table[name] = m, layout, data
    register_tilesets(write,symbols)
    return table
