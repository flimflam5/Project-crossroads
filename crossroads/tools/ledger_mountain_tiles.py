"""Original Black Ledger terrain for the eastern mountain district."""

import io
import random
import struct
from pathlib import Path

from PIL import Image, ImageDraw

from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
FOLDER = 'data/tilesets/secondary/ledger_mountain'
SYMBOL = 'LedgerMountain'
BEGIN = '// BEGIN LEDGER MOUNTAIN'
END = '// END LEDGER MOUNTAIN'

OUTDOOR = (
    (0, 0, 0), (126, 143, 100), (136, 151, 109), (146, 158, 116),
    (190, 160, 119), (202, 177, 136), (219, 190, 151), (63, 100, 78),
    (83, 115, 85), (111, 133, 92), (118, 94, 76), (144, 115, 91),
    (175, 140, 109), (99, 77, 62), (54, 52, 55), (232, 215, 178),
)
CAVE = (
    (0, 0, 0), (101, 104, 108), (110, 113, 115), (121, 123, 122),
    (129, 111, 107), (148, 129, 122), (169, 155, 141), (51, 49, 60),
    (62, 61, 72), (81, 76, 87), (113, 167, 180), (131, 184, 194),
    (164, 212, 211), (207, 231, 221), (71, 108, 127), (221, 198, 149),
)
LANTERN = (
    (0, 0, 0), (138, 117, 92), (155, 132, 99), (176, 147, 109),
    (160, 123, 89), (181, 135, 91), (203, 160, 107), (79, 61, 65),
    (100, 74, 71), (119, 89, 78), (113, 135, 128), (139, 162, 149),
    (179, 190, 147), (218, 209, 160), (71, 92, 91), (235, 180, 115),
)

# Native metatile behaviours. 0x61 and 0x65 are the existing ladder and
# south-facing doorway handlers. Tiles carry no other movement overrides.
ASSETS = {
    'meadow': (7, 0), 'heath': (7, 0), 'track': (7, 0),
    'grass': (7, 2), 'cliff': (7, 0), 'crest': (7, 0),
    'shrub': (7, 0), 'stones': (7, 0), 'jump_south': (7, 0x3B),
    'ford': (7, 0), 'trail_marker': (7, 0), 'portal': (7, 0x60),
    'floor': (8, 0), 'gravel': (8, 0), 'wall': (8, 0), 'base_wall': (8, 0),
    'boulder': (8, 0), 'calcium': (8, 0), 'ladder': (8, 0x61),
    'exit': (8, 0x65), 'ice': (8, 0x20), 'frost': (8, 0),
    'moraine': (8, 0), 'ice_wall': (8, 0),
    'warm_floor': (9, 0), 'warm_gravel': (9, 0), 'warm_wall': (9, 0),
    'warm_base_wall': (9, 0), 'warm_ladder': (9, 0x61), 'warm_exit': (9, 0x65),
    'alcove': (9, 0), 'bench': (9, 0), 'table': (9, 0), 'plaque': (9, 0),
    'rug': (9, 0), 'stool': (9, 0), 'crate': (9, 0), 'window': (9, 0), 'depth': (8, 0),
}
IDS = {name: 512 + i for i, name in enumerate(ASSETS)}


def draw_asset(name, index):
    image = Image.new('P', (16, 16))
    d = ImageDraw.Draw(image)
    r = random.Random(index + 21)

    def flecks(base, specks, count=22):
        d.rectangle((0, 0, 15, 15), fill=base)
        for _ in range(count):
            x, y = r.randrange(16), r.randrange(16)
            c = r.choice(specks)
            d.line((x, y, min(15, x + r.randrange(3)), y), fill=c)

    def rock(x, y):
        d.polygon(((x, y+5), (x+2, y+1), (x+6, y), (x+10, y+2), (x+13, y+8),
                   (x+9, y+11), (x+2, y+10)), fill=7)
        d.polygon(((x+1, y+5), (x+3, y+1), (x+6, y+1), (x+10, y+4),
                   (x+7, y+7), (x+3, y+8)), fill=10)
        d.line((x+3, y+2, x+6, y+2, x+8, y+4), fill=12)

    if name == 'depth':
        d.rectangle((0,0,15,15),fill=7)
    elif name in ('meadow', 'heath', 'grass'):
        flecks(1 if name != 'heath' else 2, (2, 3), 20)
        if name == 'grass':
            for y in (3, 8, 12):
                for x in range(2, 15, 5):
                    d.line((x-1, y-2, x+1, y+1, x+3, y-2), fill=7)
                    d.line((x, y-2, x+1, y+1), fill=9)
    elif name in ('track', 'ford', 'stones'):
        flecks(5, (4, 6), 26)
        if name == 'ford':
            for x in range(3, 16, 7):
                d.line((x, 0, x, 15), fill=4)
                d.line((x+1, 0, x+1, 15), fill=6)
            d.line((0, 0, 15, 0), fill=10)
            d.line((0, 15, 15, 15), fill=10)
        elif name == 'stones':
            rock(1, 2)
    elif name in ('cliff', 'crest', 'jump_south'):
        flecks(10, (11, 12, 13), 42)
        d.line((0, 3, 5, 1, 10, 3, 15, 2), fill=12, width=2)
        d.line((0, 12, 3, 9, 7, 14, 10, 10, 13, 13, 15, 10), fill=13, width=2)
        if name == 'crest':
            d.polygon(((0, 0), (15, 0), (15, 3), (9, 5), (6, 3), (0, 5)), fill=8)
            d.line((0, 3, 4, 2, 9, 4, 15, 2), fill=9)
        elif name == 'jump_south':
            d.line((0, 5, 5, 4, 10, 5, 15, 4), fill=15, width=2)
    elif name == 'shrub':
        flecks(1, (2, 3))
        for x, y, radius in ((6, 6, 5), (11, 8, 4), (5, 10, 4)):
            d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=7)
            d.ellipse((x-radius, y-radius, x+radius-2, y+radius-2), fill=8)
            d.arc((x-radius, y-radius, x+radius-2, y+radius-2), 190, 270, fill=9)
    elif name in ('trail_marker', 'portal'):
        flecks(4, (5, 6))
        if name == 'portal':
            d.rounded_rectangle((1, 1, 14, 17), radius=6, fill=13)
            d.rounded_rectangle((4, 4, 11, 17), radius=3, fill=14)
            d.line((2, 12, 2, 7, 6, 3, 10, 3, 13, 7), fill=11)
            d.line((2, 15, 13, 15), fill=12)
        else:
            d.line((7, 3, 7, 14), fill=10, width=2)
            d.rectangle((3, 3, 12, 8), fill=13)
            d.line((4, 4, 10, 4), fill=15)
    elif name in ('floor', 'gravel', 'warm_floor', 'warm_gravel', 'frost', 'moraine'):
        flecks({'warm_floor': 2, 'warm_gravel': 1, 'frost': 11, 'moraine': 10}.get(name, 1),
               (2, 3) if name not in ('frost', 'moraine') else (10, 11, 12), 25)
        if name in ('gravel', 'warm_gravel'):
            for x, y in ((4, 7), (10, 3), (12, 12)):
                d.line((x, y, x+1, y), fill=6)
    elif name in ('wall', 'base_wall', 'warm_wall', 'warm_base_wall', 'ice_wall'):
        frozen = name == 'ice_wall'
        flecks(14 if frozen else 8, (7, 9, 10) if frozen else (7, 9, 10), 25)
        d.polygon(((0, 0), (15, 0), (15, 4), (10, 7), (7, 3), (1, 6)), fill=10 if frozen else 9)
        d.line((0, 6, 6, 2, 10, 5, 15, 3), fill=12 if frozen else 5)
        d.line((0, 13, 4, 10, 10, 14, 15, 10), fill=7, width=2)
        if name.endswith('base_wall'):
            d.line((0, 14, 15, 14), fill=7, width=2)
    elif name in ('boulder', 'calcium'):
        flecks(1, (2, 3))
        rock(1, 2)
        if name == 'calcium':
            d.polygon(((5, 6), (6, 2), (9, 4), (10, 7), (7, 10)), fill=12)
            d.line((6, 3, 7, 6, 7, 8), fill=13)
    elif name.endswith('ladder'):
        flecks(1, (2, 3))
        d.ellipse((1, 4, 14, 15), fill=7)
        d.line((4, 2, 4, 13), fill=15, width=2)
        d.line((11, 3, 11, 14), fill=15, width=2)
        for y in (4, 7, 10, 13):
            d.line((4, y, 11, y), fill=5)
    elif name.endswith('exit'):
        flecks(1, (2, 3))
        d.rectangle((1, 2, 14, 14), fill=7)
        for y in (4, 7, 10, 13):
            d.line((2, y, 13, y), fill=15 if y == 4 else 5)
    elif name == 'ice':
        flecks(11, (10, 12), 14)
        d.line((0, 15, 7, 10, 7, 5, 14, 0), fill=13)
        d.line((2, 12, 4, 9, 6, 8), fill=12)
        d.line((10, 13, 14, 11, 15, 7), fill=10)
    else:
        flecks(2, (1, 3), 12)
        if name == 'alcove':
            d.rounded_rectangle((2, 3, 13, 14), radius=4, fill=7)
            d.rectangle((4, 7, 11, 11), fill=6)
            d.ellipse((6, 2, 9, 8), fill=15)
        elif name in ('bench', 'table', 'stool'):
            d.rectangle((3, 3, 13, 12), fill=7)
            d.rectangle((3, 3, 13, 8), fill=5)
            d.line((4, 3, 12, 3), fill=6, width=2)
        elif name == 'crate':
            d.rectangle((2, 3, 13, 13), fill=7)
            d.rectangle((3, 4, 12, 11), fill=5)
            d.line((3, 4, 12, 11), fill=6, width=2)
        elif name == 'plaque':
            d.rectangle((7, 9, 8, 14), fill=7)
            d.rectangle((2, 3, 13, 10), fill=7)
            d.line((4, 5, 11, 5), fill=13)
            d.line((4, 7, 10, 7), fill=6)
        elif name == 'rug':
            d.rectangle((0, 0, 15, 15), fill=10)
            d.rectangle((2, 2, 13, 13), outline=12)
            d.polygon(((7, 4), (11, 7), (7, 11), (4, 7)), fill=11)
        elif name == 'window':
            d.rectangle((1, 1, 14, 13), fill=7)
            d.rectangle((3, 3, 12, 11), fill=14)
            d.line((7, 3, 7, 11), fill=13)
            d.line((3, 7, 12, 7), fill=13)
    return image


def generate(write):
    sheet = Image.new('P', (128, 8 * ((len(ASSETS)*4 + 15)//16)))
    sheet.putpalette([channel for color in OUTDOOR for channel in color])
    meta, attrs = [], []
    for i, (name, (palette, behavior)) in enumerate(ASSETS.items()):
        tile = draw_asset(name, i)
        slots = []
        for dy in (0, 8):
            for dx in (0, 8):
                slot = i*4 + len(slots)
                sheet.paste(tile.crop((dx, dy, dx+8, dy+8)), (slot%16*8, slot//16*8))
                slots.append(512 + slot | (palette << 12))
        meta.extend(slots + [0] * 4)
        attrs.append(0x1000 | behavior)
    target = io.BytesIO()
    sheet.save(target, format='PNG')
    write(FOLDER+'/tiles.png', target.getvalue())
    write(FOLDER+'/metatiles.bin', struct.pack(f'<{len(meta)}H', *meta))
    write(FOLDER+'/metatile_attributes.bin', struct.pack(f'<{len(attrs)}H', *attrs))
    for index in range(16):
        colors = {7: OUTDOOR, 8: CAVE, 9: LANTERN}.get(index, [(0, 0, 0)]*16)
        data = 'JASC-PAL\r\n0100\r\n16\r\n' + '\r\n'.join(' '.join(map(str, rgb)) for rgb in colors) + '\r\n'
        write(FOLDER+f'/palettes/{index:02}.pal', data.encode())
    blocks = {
        'graphics':
            f'const u32 gTilesetTiles_{SYMBOL}[] = INCGFX_U32("{FOLDER}/tiles.png", ".4bpp.fastSmol");\n'
            f'const u16 gTilesetPalettes_{SYMBOL}[][16] = {{\n'
            + ''.join(f'    INCGFX_U16("{FOLDER}/palettes/{i:02}.pal", ".gbapal"),\n' for i in range(16))
            + '};\n',
        'metatiles':
            f'const u16 gMetatiles_{SYMBOL}[] = INCBIN_U16("{FOLDER}/metatiles.bin");\n'
            f'const u16 gMetatileAttributes_{SYMBOL}[] = INCBIN_U16("{FOLDER}/metatile_attributes.bin");\n',
        'headers':
            f'const struct Tileset gTileset_{SYMBOL} = {{ .isCompressed = TRUE, .isSecondary = TRUE, '
            f'.tiles = gTilesetTiles_{SYMBOL}, .palettes = gTilesetPalettes_{SYMBOL}, '
            f'.metatiles = gMetatiles_{SYMBOL}, .metatileAttributes = gMetatileAttributes_{SYMBOL}, '
            '.callback = NULL };\n',
    }
    for name, body in blocks.items():
        path = f'src/data/tilesets/{name}.h'
        write(path, upsert((ROOT/path).read_text(), BEGIN, END, BEGIN+'\n#if !IS_FRLG\n'+body+'#endif\n'+END))
    path = 'include/tilesets.h'
    body = f'extern const struct Tileset gTileset_{SYMBOL};\n'
    write(path, upsert((ROOT/path).read_text(), BEGIN, END, BEGIN+'\n#if !IS_FRLG\n'+body+'#endif\n'+END, externs=True))
