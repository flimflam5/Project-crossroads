"""Pack the pinned Heart & Soul New Bark room and façade art for Emerald."""
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path

from PIL import Image
from prepare_hns_ruins_pockets import pack, words
from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
DONORS = ROOT / "crossroads/donor"
SOURCE = DONORS / "hns-new-bark"
NATIVE = ROOT / "data/tilesets/secondary/western_city"
OUT_GENERAL = DONORS / "hns-routes30-31/johto_general_hns"
IN_GENERAL = DONORS / "hns-charcoal-kiln/data/tilesets/primary/johto_building_hns"
SETS = {
    "Town": (OUT_GENERAL, SOURCE / "data/tilesets/secondary/new_bark_town_hns"),
    "Lab": (IN_GENERAL, DONORS / "hns-route30-rooms/data/tilesets/secondary/house_lab_hns"),
    "Home": (IN_GENERAL, SOURCE / "data/tilesets/secondary/players_house_hns"),
}
# All original secondary metatiles used by the retained clinic, market,
# hall, shore passage and paving. Their graphics/palette-6 slots stay fixed.
NATIVE_IDS = (514, 704, 705, 706, 712, 713, 714, 720, 721, 722, 724, 732)

@lru_cache(None)
def layout(name):
    return words(SOURCE / "data/layouts" / (name + "_hns") / "map.bin")


def pack_set(write, name, variants):
    outdoor = name == "Town"
    paths = SETS[name]
    faces = [words(p / "metatiles.bin") for p in paths]
    def refs(i):
        part, local = divmod(i, 640)
        return faces[part][local * 8:local * 8 + 8]
    reference = {r for i, _ in variants for r in refs(i)}
    banks = sorted({r >> 12 for r in reference})
    assert len(banks) <= 6, (name, banks)
    used_tiles = sorted({r & 1023 for r in reference})
    sheets = [Image.open(p / "tiles.png") for p in paths]
    native_meta = words(NATIVE / "metatiles.bin")
    reserved = {r & 1023 for i in NATIVE_IDS for r in native_meta[(i-512)*8:(i-512)*8+8]}
    tile_slots = iter(i for i in range(512,1024) if i not in reserved) if outdoor else iter(range(512))
    mapping = {k:next(tile_slots) for k in used_tiles}
    image = Image.open(NATIVE / "tiles.png").copy() if outdoor else Image.new("P", (128, ((len(used_tiles)+15)//16)*8))
    if not outdoor:
        image.putpalette(sheets[0].getpalette())
    for old, new in mapping.items():
        part, index = divmod(old, 640)
        x, y = (index%16)*8, (index//16)*8
        dest = new - 512 if outdoor else new
        image.paste(sheets[part].crop((x,y,x+8,y+8)), (dest%16*8, dest//16*8))
    metas = [0] * (512*8) if outdoor else [0]*(8*len(variants))
    attrs = [0] * (len(metas)//8)
    if outdoor:
        native_attrs = words(NATIVE / "metatile_attributes.bin")
        for i in NATIVE_IDS:
            offset = i-512
            metas[offset*8:offset*8+8] = native_meta[offset*8:offset*8+8]
            attrs[offset] = native_attrs[offset]
    slots = iter(i for i in range(512,1024) if i not in NATIVE_IDS) if outdoor else iter(range(512))
    result = {}
    for i, behavior in sorted(variants):
        idx = next(slots); result[i, behavior] = idx
        offset = idx-512 if outdoor else idx
        metas[offset*8:offset*8+8] = [mapping[v&1023]|(v&0xc00)|((banks.index(v>>12)+(7 if outdoor else 0))<<12) for v in refs(i)]
        # Put the player above the floor and below ordinary objects in the GBA
        # cutaway. Roofs/walls have collision independent of the donor behavior.
        attrs[offset] = 0x1000 | behavior
    folder = ('data/tilesets/secondary/' if outdoor else 'data/tilesets/primary/')+'new_bark_'+name.lower()
    buf=io.BytesIO();image.save(buf,format='PNG')
    write(folder+'/tiles.png',buf.getvalue())
    write(folder+'/metatiles.bin',pack(metas));write(folder+'/metatile_attributes.bin',pack(attrs))
    for index in range(16):
        bank=index-7 if outdoor else index
        if 0<=bank<len(banks):
            source=banks[bank]
            palette=paths[int(source>=7)]/'palettes'/f'{source:02}.pal'
        else:
            palette=NATIVE/'palettes'/f'{index:02}.pal'
        write(folder+f'/palettes/{index:02}.pal',palette.read_bytes())
    return result, folder


def verify_inputs():
    manifest=json.loads((SOURCE/'source-sha256.json').read_text())
    assert manifest['revision']=='167aa6d537b109bb229c231ddce4616974c4da71'
    for path,digest in manifest['files'].items():
        assert hashlib.sha256((SOURCE/path).read_bytes()).hexdigest()==digest,path


def register(write, sets):
    blocks={key:[] for key in ('graphics','metatiles','headers','externs')}
    for key,folder in sets:
        symbol='HgssNewBark'+key
        blocks['graphics'].append(f'const u32 gTilesetTiles_{symbol}[] = INCGFX_U32("{folder}/tiles.png", ".4bpp.fastSmol");\n'
            + f'const u16 gTilesetPalettes_{symbol}[][16] = {{\n'
            + ''.join(f'    INCGFX_U16("{folder}/palettes/{i:02}.pal", ".gbapal"),\n' for i in range(16))+'};\n')
        blocks['metatiles'].append(f'const u16 gMetatiles_{symbol}[] = INCBIN_U16("{folder}/metatiles.bin");\n'
            + f'const u16 gMetatileAttributes_{symbol}[] = INCBIN_U16("{folder}/metatile_attributes.bin");\n')
        blocks['headers'].append(f'const struct Tileset gTileset_{symbol} = {{ .isCompressed = TRUE, .isSecondary = {"TRUE" if key=="Town" else "FALSE"}, '
            + f'.tiles = gTilesetTiles_{symbol}, .palettes = gTilesetPalettes_{symbol}, .metatiles = gMetatiles_{symbol}, '
            + f'.metatileAttributes = gMetatileAttributes_{symbol}, .callback = NULL }};\n')
        blocks['externs'].append(f'extern const struct Tileset gTileset_{symbol};\n')
    for kind, rows in blocks.items():
        path='include/tilesets.h' if kind=='externs' else f'src/data/tilesets/{kind}.h'
        a,b='// BEGIN HGSS NEW BARK','// END HGSS NEW BARK'
        write(path,upsert((ROOT/path).read_text(),a,b,a+'\n#if !IS_FRLG\n'+''.join(rows)+'#endif\n'+b,externs=kind=='externs'))
