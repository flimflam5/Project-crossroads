"""Give Route 40 the boardwalk and rail tiles visible across the Olivine edge."""
import io
import struct
from pathlib import Path
from PIL import Image
from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
DIR = 'data/tilesets/secondary/ledger_coast_edge'
WEST = ROOT/'data/tilesets/secondary/western_city'
CITY = ROOT/'data/tilesets/secondary/bl_gym_olivine'
LAND = ROOT/'data/tilesets/primary/bl_gym_olivine'
STAMPS = (0x200, 0x201, 0x203, 0x307, 0x30e, 0x315)


def words(path):
    return list(v for v, in struct.iter_unpack('<H',path.read_bytes()))


def generate(write):
    # All six IDs belong to the city. Only 0x336 is used locally. The
    # promenade also streams 0x202. Keep those two unchanged, including
    # the sand and timber palettes. No new metatile IDs enter a save.
    base = Image.open(WEST/'tiles.png').copy()
    sheets = [Image.open(p/'tiles.png') for p in (LAND, CITY)]
    rows, attrs = [words(WEST/name) for name in ('metatiles.bin','metatile_attributes.bin')]
    # Route 40's private copy predates the empty Route 35 connection
    # padding. That tail is unused here. Preserve the original bank size.
    assert len(rows)==len(attrs)*8 and len(attrs)==512
    assert not any(rows[490*8:]) and not any(attrs[490:])
    rows,attrs=rows[:490*8],attrs[:490]
    source, flags = [words(CITY/name) for name in ('metatiles.bin','metatile_attributes.bin')]
    used = {v & 1023 for n in (2,0x136) for v in rows[n*8:n*8+8]}
    free = iter(i for i in range(0x2a0,0x2e0) if i not in used)
    copies = {}
    for idx in STAMPS:
        n = idx-512
        attrs[n] = flags[n]
        for offset in range(n*8,n*8+8):
            word = source[offset]
            ref = word & 1023
            if ref in (0x1C6, 0x1C7):  # Live General ocean animation underneath the rocks
                rows[offset] = word
                continue
            if ref not in copies:
                slot = next(free)
                copies[ref] = slot
                tile, dest = ref%512, slot-512
                x,y = tile%16*8,tile//16*8
                assert (dest//16+1)*8 <= base.height
                base.paste(sheets[ref//512].crop((x,y,x+8,y+8)),(dest%16*8,dest//16*8))
            rows[offset] = (word & 0xfc00) | copies[ref]
    output = io.BytesIO()
    base.save(output,format='PNG',bits=4)
    write(DIR+'/tiles.png',output.getvalue())
    for name,values in [('metatiles',rows),('metatile_attributes',attrs)]:
        write(f'{DIR}/{name}.bin',struct.pack(f'<{len(values)}H',*values))
    paths = [(CITY if i in (9,12) else WEST).relative_to(ROOT) for i in range(16)]
    name = 'LedgerCoastEdge'
    blocks = {
        'graphics': f'const u32 gTilesetTiles_{name}[] = INCGFX_U32("{DIR}/tiles.png", ".4bpp.fastSmol");\n'
            f'const u16 gTilesetPalettes_{name}[][16] = {{\n'
            + ''.join(f'    INCGFX_U16("{p}/palettes/{i:02}.pal", ".gbapal"),\n' for i,p in enumerate(paths)) + '};',
        'metatiles':f'const u16 gMetatiles_{name}[] = INCBIN_U16("{DIR}/metatiles.bin");\n'
            f'const u16 gMetatileAttributes_{name}[] = INCBIN_U16("{DIR}/metatile_attributes.bin");',
        'headers':f'const struct Tileset gTileset_{name} = {{ .isCompressed = TRUE, .isSecondary = TRUE, '
            f'.tiles = gTilesetTiles_{name}, .palettes = gTilesetPalettes_{name}, '
            f'.metatiles = gMetatiles_{name}, .metatileAttributes = gMetatileAttributes_{name}, .callback = InitTilesetAnim_Slateport }};',
    }
    start, end = '// BEGIN LEDGER COAST EDGE','// END LEDGER COAST EDGE'
    for key, text in blocks.items():
        path = f'src/data/tilesets/{key}.h'
        write(path, upsert((ROOT/path).read_text(), start, end, f'{start}\n#if !IS_FRLG\n{text}\n#endif\n{end}'))
    path = 'include/tilesets.h'
    section = f'{start}\n#if !IS_FRLG\nextern const struct Tileset gTileset_{name};\n#endif\n{end}'
    write(path,upsert((ROOT/path).read_text(),start,end,section,externs=True))
