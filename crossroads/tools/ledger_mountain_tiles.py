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
# Dedicated palettes for the timber shrine and the high-altitude panorama.
# Slots are appended, retaining all older floor, ladder and rock indices.
LACQUER = (
    (0,0,0), (38,31,48), (66,44,54), (100,57,61), (136,60,55),
    (181,72,54), (224,114,73), (255,180,81), (255,228,146), (255,251,213),
    (45,57,70), (60,85,88), (98,126,117), (164,173,130),
    (106,78,60), (177,125,83),
)
ALPINE = (
    (0,0,0), (43,60,78), (61,77,105), (80,106,133),
    (101,141,165), (129,163,182), (159,190,208), (179,210,218), (205,228,226),
    (228,241,235), (254,254,246), (42,88,92), (52,112,102),
    (142,69,74), (219,99,73), (255,205,121),
)
ASSETS.update({f'altar_{x}_{y}':(10,0) for y in range(4) for x in range(7)})
ASSETS.update({f'horizon_{x}_{y}':(11,0) for y in range(3) for x in range(12)})
ASSETS.update({key:(11,0) for key in ('sky','rock_face','snow','snow_fir','flag')})
assert len(ASSETS)*4 <= 512


def mountain_view():
    """Seamless distant peaks in three planes, wrapping every twelve blocks."""
    image = Image.new('P', (192,48), 4)
    d = ImageDraw.Draw(image)
    for y,shade in ((3,5),(7,6),(12,7),(21,8)):
        d.rectangle((0,y,191,47),fill=shade)
    for x,y in ((27,8),(70,11),(118,5),(169,9)):
        d.line((x-12,y,x+11,y),fill=8)
        d.line((x-6,y-1,x+7,y-1),fill=8)
    for x,y,w,shade in ((-8,7,39,6),(49,4,32,6),(97,7,28,6),(160,5,34,6),(184,7,39,6),
                        (16,13,31,4),(84,10,44,4),(137,17,37,4),
                        (41,24,39,3),(113,22,36,3),(174,19,40,3),(-18,19,40,3)):
        d.polygon(((x-w,y+34),(x-6,y+6),(x,y),(x+9,y+9),(x+w,y+34)),fill=shade)
        d.polygon(((x,y),(x+7,y+8),(x+w,y+34),(x+9,y+23),(x+4,y+13),(x+7,y+22),(x-2,y+10)),fill=shade-1)
        d.polygon(((x-14,y+13),(x,y),(x+9,y+9),(x+3,y+6),(x+4,y+10),
                   (x-1,y+6),(x-8,y+14),(x-6,y+8)),fill=9)
    for x in range(0,192,3):
        h = 5 + (x*7 % 9)
        d.polygon(((x-3,47),(x,47-h),(x+3,47)),fill=2)
    d.line((0,47,191,47),fill=1)
    return image


def lantern_shrine():
    """Carved lintel, hanging lanterns, brass bell and stone foundation."""
    image = Image.new('P', (112,64), 2)
    d = ImageDraw.Draw(image)
    for x in range(0,112,8):
        d.rectangle((x,0,x+6,63),fill=3)
        d.line((x+1,0,x+1,60),fill=14)
    for x in (16,38,73,95):
        d.rectangle((x-4,20,x+4,58), fill=1)
        d.rectangle((x-3,20,x+3,55), fill=4)
        d.line((x-2,20,x-2,54),fill=6,width=2)
        d.rectangle((x-5,53,x+5,58),fill=10)
        d.line((x-4,54,x+4,54), fill=12)
        for y in (29,49):
            d.line((x-3,y,x+3,y),fill=7)
    d.rectangle((43,23,68,56),fill=1)
    d.line((56,21,56,53),fill=8,width=2)
    d.ellipse((49,33,63,48),fill=15)
    d.rectangle((49,40,63,48),fill=15)
    d.line((52,37,52,46),fill=7,width=3)
    d.line((52,38,52,41),fill=9)
    d.rectangle((47,47,65,49),fill=7)
    d.line((49,47,63,47),fill=8)
    d.line((0,56,111,56),fill=7,width=2)
    d.rectangle((0,58,111,63),fill=10)
    d.line((0,59,111,59),fill=12)
    for x in (5,27,84,106):
        d.line((x,23,x,31),fill=1)
        d.rounded_rectangle((x-5,31,x+5,43),radius=4,fill=5,outline=1)
        d.rectangle((x-2,32,x+2,42),fill=7)
        d.line((x-1,34,x-1,40),fill=8)
        d.line((x-2,44,x+2,44),fill=1)
    for x in range(112):
        y=3+int(10*(1-abs(x-56)/56)**0.5)
        d.line((x,y,x,y+12),fill=10 if x%4==0 else 11)
        d.line((x,y+12,x,y+16),fill=1)
        for off,c in ((0,13),(2,12),(10,12),(14,7)):
            d.point((x,y+off),fill=c)
    d.rectangle((48,19,63,30),outline=7,fill=1)
    d.polygon(((56,20),(60,25),(56,29),(52,25)),fill=7)
    return image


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

    if name.startswith(('horizon_', 'altar_')):
        panel, x, y = name.split('_')
        x, y = 16*int(x),16*int(y)
        art = mountain_view() if panel=='horizon' else lantern_shrine()
        return art.crop((x,y,x+16,y+16))
    if name == 'sky':
        d.rectangle((0,0,15,15),fill=4)
    elif name == 'rock_face':
        flecks(2,(3,4),16)
        d.polygon(((0,2),(4,1),(11,3),(15,1),(15,7),(7,9),(2,6),(0,7)),fill=3)
        d.line((0,6,4,4,11,7,15,5),fill=5)
        d.line((8,8,6,13,9,15),fill=1)
    elif name in ('snow','snow_fir','flag'):
        flecks(9,(8,10),13)
        if name=='snow_fir':
            d.ellipse((1,9,14,15),fill=6)
            d.rectangle((7,11,8,14),fill=1)
            for y,radius in ((12,7),(9,6),(6,4)):
                d.polygon(((7-radius,y),(7,y-6),(7+radius,y)),fill=11)
                d.polygon(((7-radius,y-1),(7,y-6),(7+radius-1,y-2),(5,y-2)),fill=7)
                d.line((7-radius+2,y-3,7,y-6,7+radius-1,y-3),fill=10)
        elif name=='flag':
            d.ellipse((1,9,12,15),fill=2)
            d.ellipse((2,10,11,12),fill=5)
            d.line((5,0,5,12),fill=1,width=2)
            d.polygon(((7,0),(15,3),(7,7)),fill=13)
            d.polygon(((7,0),(14,3),(7,4)),fill=14)
            d.line((7,0,7,6),fill=15)
    elif name == 'depth':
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


# Route 44 renders the eastern column of the Supply Office before the
# camera switches to Mahogany's tileset. Keep its map IDs, but relocate
# the 13 unique 8x8 references after the original mountain artwork.
OFFICE = ROOT/'data/tilesets/secondary/bl_gym_mahogany'
OFFICE_BLOCKS = (0x3CA, 0x3CE, 0x3D2)
OFFICE_TILES = (0x246, *range(0x2F6,0x2FA), *range(0x306,0x30A), 0x319,0x31A,0x31F,0x320)
OFFICE_PALETTES = {6:6, 9:12}


def add_supply_office(sheet, meta, attrs):
    first = len(ASSETS)*4
    lookup = {tile:512+first+i for i,tile in enumerate(OFFICE_TILES)}
    with Image.open(OFFICE/'tiles.png') as source:
        assert source.mode=='P' and source.width==128
        for tile,dest in lookup.items():
            x,y = tile%16*8, (tile-512)//16*8
            sheet.paste(source.crop((x,y,x+8,y+8)), (dest%16*8,(dest-512)//16*8))
    blocks = (OFFICE/'metatiles.bin').read_bytes()
    layers = (OFFICE/'metatile_attributes.bin').read_bytes()
    # The far west buffer of Route 44 also receives Mahogany IDs 0x3e8
    # and 0x3e9 outside camera range. Leave those records empty but valid.
    count = 512
    meta.extend([0]*(count*8-len(meta)))
    attrs.extend([0]*(count-len(attrs)))
    for block in OFFICE_BLOCKS:
        index = block-512
        refs = struct.unpack_from('<8H',blocks,index*16)
        meta[8*index:8*index+8] = [lookup[t&1023] | (t&0xC00) | OFFICE_PALETTES[t>>12]<<12 for t in refs]
        attrs[index] = struct.unpack_from('<H',layers,index*2)[0]


def generate(write):
    count = len(ASSETS)*4 + len(OFFICE_TILES)
    assert count<=512 and len(ASSETS)<=OFFICE_BLOCKS[0]-512
    sheet = Image.new('P', (128, 8 * ((count + 15)//16)))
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
    add_supply_office(sheet, meta, attrs)
    target = io.BytesIO()
    sheet.save(target, format='PNG')
    write(FOLDER+'/tiles.png', target.getvalue())
    write(FOLDER+'/metatiles.bin', struct.pack(f'<{len(meta)}H', *meta))
    write(FOLDER+'/metatile_attributes.bin', struct.pack(f'<{len(attrs)}H', *attrs))
    extra_palettes = {dest:(OFFICE/f'palettes/{src:02}.pal').read_bytes() for src,dest in OFFICE_PALETTES.items()}
    for index in range(16):
        if index in extra_palettes:
            write(FOLDER+f'/palettes/{index:02}.pal',extra_palettes[index])
            continue
        colors = {7: OUTDOOR, 8: CAVE, 9: LANTERN, 10: LACQUER, 11: ALPINE}.get(index, [(0, 0, 0)]*16)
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
