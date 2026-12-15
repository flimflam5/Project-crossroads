"""Original indexed GBA art for Goldenrod's brick district and public interiors."""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

from johto_original_maps import ROOT, pack, unpack
from tileset_registration import upsert

CITY = (('172026','39464a','606a65','9b9983','d9c7a0','eee0b8','a25243','cb7554',
         '554059','214d60','2e7785','70b1af','5d704b','8fa85a','d4ae54','ffffff'),)
ROOM = (
    ('17191e','282b36','424551','737783','a7a8ac','d6d5cb','f3e8cd','7e5f55',
     'a17d63','be9e76','f5cf98','713b4b','a05f64','63716e','8b9c79','e4dddd'),
    ('151b24','233442','30586a','487791','72a5ab','add4c5','e0edd5','2f494e',
     '506c60','b8ad79','f0cd83','7b5146','bd7d57','71413d','ac6a71','ffffff'),
    ('1d1921','34303c','534959','79656f','a49494','c0ab9d','ead5bc','4d413b',
     '716047','a27c56','d2a872','4d6448','779459','a6be72','765666','c38794'),
)


def encode_png(sheet):
    out = BytesIO()
    sheet.save(out, format='PNG')
    return out.getvalue()


def pal_text(colors):
    triples = [(int(c[0:2],16),int(c[2:4],16),int(c[4:6],16)) for c in colors]
    return ('JASC-PAL\r\n0100\r\n16\r\n' +
            ''.join(f'{r} {g} {b}\r\n' for r,g,b in triples)).encode()


class Tiles:
    """Pack an authored 16×16 square into four 8×8 native graphics."""
    def __init__(self, base=None, preserve=()):
        self.base = base
        self.blank = 0
        self.cache = {bytes(64):0}
        self.metas = [0] * 4096
        self.attrs = [0] * 512
        self.img = Image.new('P',(128,256))
        self.img.putpalette([int(c[i:i+2],16) for c in ROOM[0] for i in (0,2,4)])
        if base is None:
            self.char_slots = iter(range(1,512))
            self.meta_slots = iter(range(512))
            self.origin = 0
        else:
            self.origin = 512
            self.img = Image.open(base/'tiles.png').copy()
            self.metas = list(unpack((base/'metatiles.bin').read_bytes()))
            self.attrs = list(unpack((base/'metatile_attributes.bin').read_bytes()))
            # Keep the complete animation/door character region and every
            # graphic used by visible old map cells or neighboring camera strips.
            refs = {r for i in preserve if i>=512 for r in self.metas[(i-512)*8:(i-511)*8]}
            assert all(r>>12 != 12 for r in refs)
            # Slateport overwrites characters 736..739 every sixteen frames.
            # They were allocated to the Name Rater roof on the old ROM.
            used = {r&1023 for r in refs} | set(range(512,640)) | set(range(736,740))
            self.char_slots = (i for i in range(640,1024) if i not in used)
            self.meta_slots = (i for i in range(511,-1,-1) if i+512 not in preserve)

    def block(self, art, bank, behavior=0):
        local = next(self.meta_slots)
        chars = []
        for x,y in ((0,0),(8,0),(0,8),(8,8)):
            tile = art.crop((x,y,x+8,y+8))
            pixels = tile.tobytes()
            if pixels not in self.cache:
                address = next(self.char_slots)
                self.cache[pixels] = address
                index = address - self.origin
                self.img.paste(tile, (index%16*8,index//16*8))
            chars.append((bank<<12)|self.cache[pixels])
        self.metas[local*8:local*8+8] = chars+[0,0,0,0]
        self.attrs[local] = 0x1000|behavior
        return self.origin+local

    def registers(self, write, folder, symbol, callback):
        write(folder+'/tiles.png',encode_png(self.img))
        write(folder+'/metatiles.bin',pack(self.metas))
        write(folder+'/metatile_attributes.bin',pack(self.attrs))
        for b in range(16):
            if self.base is not None and b != 12:
                value = (self.base/'palettes'/f'{b:02}.pal').read_bytes()
            else:
                value = pal_text(CITY[0] if self.base else ROOM[b%len(ROOM)])
            write(folder+f'/palettes/{b:02}.pal', value)

        return {
            'graphics':f'const u32 gTilesetTiles_{symbol}[] = INCGFX_U32("{folder}/tiles.png", ".4bpp.fastSmol");\n'
                +f'const u16 gTilesetPalettes_{symbol}[][16] = {{\n'
                +''.join(f'    INCGFX_U16("{folder}/palettes/{i:02}.pal", ".gbapal"),\n' for i in range(16))+'};',
            'metatiles':f'const u16 gMetatiles_{symbol}[] = INCBIN_U16("{folder}/metatiles.bin");\n'
                +f'const u16 gMetatileAttributes_{symbol}[] = INCBIN_U16("{folder}/metatile_attributes.bin");',
            'headers':f'const struct Tileset gTileset_{symbol} = {{ .isCompressed = TRUE, '
                +f'.isSecondary = {"TRUE" if self.base else "FALSE"}, .tiles = gTilesetTiles_{symbol}, '
                +f'.palettes = gTilesetPalettes_{symbol}, .metatiles = gMetatiles_{symbol}, '
                +f'.metatileAttributes = gMetatileAttributes_{symbol}, .callback = {callback} }};',
            'externs':f'extern const struct Tileset gTileset_{symbol};',
        }


def register(write, *blocks):
    for key in ('graphics','metatiles','headers','externs'):
        path = 'include/tilesets.h' if key=='externs' else f'src/data/tilesets/{key}.h'
        start, end = '// BEGIN LEDGER GOLDENROD', '// END LEDGER GOLDENROD'
        body = '\n'.join(block[key] for block in blocks)
        text = start+'\n#if !IS_FRLG\n'+body+'\n#endif\n'+end
        write(path,upsert((ROOT/path).read_text(),start,end,text,externs=key=='externs'))


def block_color(base=0):
    image = Image.new('P',(16,16),base)
    return image,ImageDraw.Draw(image)


def outdoor(pack, width, height, roof, accent, door_columns):
    """Stamp original shopfronts on the existing city grid."""
    front = Image.new('P',(width*16,height*16),0)
    d = ImageDraw.Draw(front)
    right, bottom = front.width-1, front.height-1
    d.rectangle((0,0,right,bottom),fill=1)
    d.rectangle((0,2,right-1,29),fill=roof)
    d.rectangle((2,0,right-2,6),fill=accent)
    for y in (11,19,27):
        d.line((1,y,right-2,y),fill=1,width=2)
        d.line((1,y+2,right-2,y+2),fill=accent)
    d.rectangle((1,30,right-2,36),fill=3)
    d.rectangle((1,37,right-2,bottom-2),fill=4)
    for y in range(42,bottom-2,8):
        d.line((2,y,right-3,y),fill=3)
        for x in range(4+(y%16),right-4,16):
            d.line((x,y,x,y+5),fill=3)
    for x in range(1,width-1):
        d.rectangle((x*16+2,39,x*16+13,51),fill=1)
        d.rectangle((x*16+4,41,x*16+11,48),fill=10)
        d.line((x*16+4,42,x*16+9,42),fill=11)
    d.rectangle((3,49,right-3,54),fill=accent)
    for x in door_columns:
        d.rectangle((16*x,front.height-15,16*x+15,bottom-2),fill=2)
        d.rectangle((16*x+2,front.height-13,16*x+13,bottom),fill=0)
        d.line((16*x+1,bottom-2,16*x+14,bottom-2),fill=14)
    blocks=[]
    for y in range(height):
        for x in range(width):
            art=front.crop((16*x,16*y,16*x+16,16*y+16))
            door=y==height-1 and x in door_columns
            blocks.append((0x3000 if door else 0x400)|pack.block(art,12,0x61 if door else 0))
    return blocks


def exterior_props(builder):
    grass,d=block_color(12)
    d.point([(1,3),(7,12),(14,5),(5,7),(11,14)],fill=13)
    tree,d=block_color(12)
    d.rectangle((6,6,9,14),fill=7)
    d.ellipse((1,0,14,11),fill=2)
    d.ellipse((1,0,13,9),fill=12)
    d.arc((2,1,12,8),180,320,fill=13,width=2)
    flowers,d=block_color(12)
    d.line((0,0,15,0),fill=3,width=2);d.line((0,15,15,15),fill=3,width=2)
    for x,y in ((3,5),(9,9),(12,5),(5,12)):
        d.ellipse((x-1,y-1,x+1,y+1),fill=7 if x%2 else 14)
    paving,d=block_color(3)
    for y in (0,8):
        d.line((0,y,15,y),fill=2)
        d.line((0 if y else 8,y,0 if y else 8,y+7),fill=2)
    bench,d=block_color(3)
    d.rectangle((1,4,14,10),fill=1)
    d.rectangle((2,4,13,7),fill=7);d.rectangle((2,9,13,10),fill=14)
    return {n:(0x400 if n in ('tree','bench') else 0x3000)|builder.block(im,12)
            for n,im in dict(grass=grass,tree=tree,flowers=flowers,paving=paving,bench=bench).items()}


def interior_set(builder):
    cells = {}
    for shade in range(3):
        def add(key, initial, paint, *, solid=False, behavior=0):
            im,d = block_color(initial)
            paint(d)
            cells[shade,key] = (0x400 if solid else 0x3000)|builder.block(im,shade,behavior)

        add('floor',6,lambda d:[d.line((0,y,15,y),fill=5) for y in (0,8)])
        add('carpet',11,lambda d:(d.rectangle((0,0,15,15),outline=12),d.point([(4,4),(11,11)],fill=6)))
        add('side',2,lambda d:(d.line((1,0,1,15),fill=3,width=2),d.line((13,0,13,15),fill=4,width=2)),solid=True)
        add('wall',4,lambda d:(d.rectangle((0,1,15,3),fill=3),d.rectangle((0,10,15,14),fill=7)),solid=True)
        add('window',4,lambda d:(d.rectangle((1,1,14,11),fill=1),d.rectangle((2,2,13,9),fill=2),d.line((3,3,12,3),fill=5)),solid=True)
        add('rack',7,lambda d:(d.rectangle((1,1,14,13),fill=1),
            [d.rectangle((x,y,x+2,y+3),fill=x%4+8) for x in (2,6,10) for y in (2,8)],
            d.line((0,13,15,13),fill=4,width=2)),solid=True)
        add('counter',6,lambda d:(d.rectangle((0,3,15,11),fill=1),d.rectangle((0,3,15,8),fill=8),d.line((0,3,15,3),fill=10)),solid=True,behavior=0x80)
        add('table',6,lambda d:(d.rectangle((1,1,14,14),fill=7),d.rectangle((2,2,13,10),fill=9),d.line((3,3,12,3),fill=10)),solid=True)
        add('plant',6,lambda d:(d.rectangle((5,8,10,13),fill=7),d.ellipse((2,1,13,9),fill=13),d.arc((3,2,12,8),180,330,fill=14,width=2)),solid=True)
        add('machine',6,lambda d:(d.rectangle((1,1,14,13),fill=1),d.rectangle((3,2,12,8),fill=13),d.line((4,4,10,4),fill=5),d.point((10,10),fill=10)),solid=True)
        add('bin',6,lambda d:(d.rectangle((1,2,14,13),fill=8),d.rectangle((2,3,12,7),fill=10),d.line((3,11,12,11),fill=7)),solid=True)
        add('bench',6,lambda d:(d.rectangle((1,4,14,11),fill=8),d.rectangle((1,4,14,7),fill=10),d.line((0,11,15,11),fill=7,width=2)),solid=True)
        add('bed',6,lambda d:(d.rectangle((1,1,14,14),fill=7),d.rectangle((2,2,13,13),fill=11),d.rectangle((3,3,12,6),fill=5)),solid=True)
        add('stairs',2,lambda d:[d.line((2,y,13,y),fill=4+y//3) for y in (2,5,8,11,14)],behavior=0x61)
        add('exit',6,lambda d:(d.rectangle((1,1,14,14),fill=11),d.rectangle((2,2,13,13),outline=12)),behavior=0x65)
        add('void',0,lambda d:None,solid=True)
    return cells
