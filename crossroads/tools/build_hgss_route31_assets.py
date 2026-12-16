"""Repack H&S Route 30/31 artwork around Black Ledger's shared Cherrygrove seam."""
import hashlib
import io
import json
import struct
from functools import lru_cache
from pathlib import Path

from PIL import Image
from tileset_registration import upsert

ROOT = Path(__file__).resolve().parents[2]
DONOR = ROOT / "crossroads/donor/hns-routes30-31"
WESTERN = ROOT / "data/tilesets/secondary/western_city"
OUT = "data/tilesets/secondary/hns_routes30_31"
SYMBOL = "HnsRoutes30And31"
SEAM_IDS = (514, 704, 705, 706, 712, 713, 714)
DONOR_BANK_WIDTH = 640


def shorts(path):
    blob = path.read_bytes()
    return struct.unpack(f"<{len(blob) // 2}H", blob)


def pack(values):
    return struct.pack(f"<{len(values)}H", *values)


@lru_cache(None)
def metatile_slots():
    used = {cell & 1023 for name in ("Route30", "Route31")
            for cell in shorts(DONOR / f"{name}_hns.bin")}
    slots = (i for i in range(512, 1024) if i not in SEAM_IDS)
    base = {source: next(slots) for source in sorted(used)}
    # Appending keeps every existing Route 30/31 tile and every saved map
    # reference stable. Both gate façades use the Johto General definitions.
    gate = ROOT / "crossroads/donor/hns-route29-gate/data/layouts"
    front = shorts(gate / "Route29_hns/map.bin")
    rear = shorts(gate / "Route46_hns.bin")
    extra = {front[y*70+x]&1023 for y in range(7,12) for x in range(32,38)}
    extra |= {rear[y*27+x]&1023 for y in range(39,46) for x in range(8,14)}
    extra |= {0x085, 0x083}  # Left-facing ledge and its left end.
    base.update((source, next(slots)) for source in sorted(extra - used))
    route36 = ROOT / "crossroads/donor/hns-route36/Route36_hns.bin"
    route36_extras = {v & 1023 for v in shorts(route36)}
    assert max(route36_extras) < DONOR_BANK_WIDTH
    for source in sorted(route36_extras - base.keys()):
        base[source] = next(slots)
    return base


# This four-wide facade has its door in column three. Its HGSS footprint
# requires the door in column two to leave the Apricorn tree on open grass.
MIRRORED_HOUSE = (
    (0x2dd, 0x2de, 0x2df, 0x2e5),
    (0x2d9, 0x2da, 0x2db, 0x2dc),
    (0x2e1, 0x2e2, 0x2e3, 0x2e4),
    (0x2e9, 0x2ea, 0x2eb, 0x2ec),
)
MIRRORED_START = 0x3e0


GROUND_IDS = (0,1,8,9,0xd3,0xd4,0xd5,0xdb,0xdc,0xdd,0xe3,0xe4,0xe5)


def ground_cell(donor_id):
    """Metatile with both painted ground layers behind the player's sprite."""
    return 0x3c0 + GROUND_IDS.index(donor_id)


def project_cell(donor_id):
    return metatile_slots()[donor_id]


def colors(path):
    triples = (map(int, row.split()) for row in path.read_text().splitlines()[3:19])
    return [(r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10) for r, g, b in triples]


def generate(write):
    for name, expected in json.loads((DONOR / "source-sha256.json").read_text()).items():
        assert hashlib.sha256((DONOR / name).read_bytes()).hexdigest() == expected, name
    source = (DONOR / "johto_general_hns", DONOR / "cherrygrove_city_hns")
    sheets = [Image.open(p / "tiles.png") for p in source]
    metas = [shorts(p / "metatiles.bin") for p in source]
    attrs = [shorts(p / "metatile_attributes.bin") for p in source]
    palettes = [colors(source[i >= 7] / "palettes" / f"{i:02}.pal") for i in range(13)]
    banks = json.loads((DONOR / "packing.json").read_text())
    assert len(banks) == 6 and all(len(bank) <= 15 for bank in banks)

    target = Image.new("P", (128, 256))
    target.putpalette(sheets[0].getpalette())
    # Shared boundary references tile 582 in palette 6. All other graphics
    # used by these seven metatiles already live in the General primary.
    seam = Image.open(WESTERN / "tiles.png")
    target.paste(seam.crop((48,32,56,40)), (48,32))
    free_tiles = iter(i for i in range(512,1024) if i != 582)
    tile_slots = {}
    def remap(ref):
        source_bank = ref >> 12
        group, local = divmod(ref & 1023, DONOR_BANK_WIDTH)
        x, y = local % 16 * 8, local // 16 * 8
        indices = sheets[group].crop((x,y,x+8,y+8)).tobytes()
        if not any(indices):
            return 0
        used = {palettes[source_bank][i] for i in indices if i}
        bank_index = next(i for i, bank in enumerate(banks) if used.issubset(bank))
        bank = banks[bank_index]
        pixels = bytes(1 + bank.index(palettes[source_bank][i]) if i else 0 for i in indices)
        if pixels not in tile_slots:
            slot = next(free_tiles); tile_slots[pixels] = slot
            offset = slot - 512
            target.paste(Image.frombytes("P", (8,8), pixels), (offset%16*8,offset//16*8))
        return tile_slots[pixels] | (ref & 0xC00) | ((bank_index+7) << 12)

    new_meta = [0] * (512*8)
    new_attrs = [0] * 512
    original_meta, original_attrs = shorts(WESTERN/"metatiles.bin"), shorts(WESTERN/"metatile_attributes.bin")
    for metro in SEAM_IDS:
        offset = metro-512
        new_meta[offset*8:(offset+1)*8] = original_meta[offset*8:(offset+1)*8]
        new_attrs[offset] = original_attrs[offset]
    # The original Cherrygrove civic buildings use primary sheet pixels and
    # banks 1, 2, 5 and the preserved WesternCity bank 6. Give the five
    # missing facade pieces private metatile numbers without changing any
    # existing route ID or allocating additional character graphics.
    for original, alias in {0x2d0:0x3d0, 0x2d4:0x3d4, 0x2d1:0x3d1,
                            0x2d2:0x3d2, 0x2dc:0x3dc}.items():
        src = original - 512
        dst = alias - 512
        refs = original_meta[src*8:(src+1)*8]
        assert all((r & 1023) < 512 and (r >> 12) <= 6 for r in refs)
        assert alias not in metatile_slots().values()
        new_meta[dst*8:(dst+1)*8] = refs
        attr = original_attrs[src]
        new_attrs[dst] = (attr & ~255) | 0x60 if original == 0x2dc else attr
    # Assemble a single outcrop from the inner four quadrants of the
    # existing two-by-two ocean rock. The shore has one-cell promontories.
    general = shorts(ROOT/"data/tilesets/primary/general/metatiles.bin")
    rock = 0x3d6 - 512
    corners = ((0x150,3),(0x151,2),(0x158,1),(0x159,0))
    new_meta[rock*8:rock*8+8] = [general[id_*8+layer+quad]
        for layer in (0,4) for id_,quad in corners]
    new_attrs[rock] = 0x1000
    # Straight north-facing beach, the vertical mirror of native 0x12c.
    beach = 0x3d7 - 512
    new_meta[beach*8:beach*8+8] = [general[0x12c*8+layer+quad] ^ 0x0800
        for layer in (0,4) for quad in (2,3,0,1)]
    new_attrs[beach] = 0x1015
    for id_, slot in metatile_slots().items():
        group, local = divmod(id_, DONOR_BANK_WIDTH)
        offset = slot-512
        new_meta[offset*8:(offset+1)*8] = [remap(v) for v in metas[group][local*8:(local+1)*8]]
        attr = attrs[group][local]
        # Keep the donor door image, using the static Emerald door transition.
        # This tileset has no Emerald door animation entry. Headbutt is a DS
        # field action; retain the artwork and the authored tree collision.
        behavior = {0xf0: 0, 0x69: 0x60}.get(attr&255, attr&255)
        new_attrs[offset] = (attr & ~255) | behavior
    assert not set(range(MIRRORED_START,MIRRORED_START+16)).intersection([*metatile_slots().values(),*SEAM_IDS])
    for y, row in enumerate(MIRRORED_HOUSE):
        for x, source_id in enumerate(reversed(row)):
            original = project_cell(source_id) - 512
            dest = MIRRORED_START - 512 + y*4+x
            refs = new_meta[original*8:(original+1)*8]
            new_meta[dest*8:(dest+1)*8] = [refs[i^1]^0x400 for i in range(8)]
            new_attrs[dest] = new_attrs[original]
    for source in GROUND_IDS:
        alias=ground_cell(source)
        assert alias not in metatile_slots().values() and alias not in SEAM_IDS
        dest,origin=alias-512,project_cell(source)-512
        new_meta[dest*8:dest*8+8]=new_meta[origin*8:origin*8+8]
        new_attrs[dest]=(new_attrs[origin]&0x0fff)|0x1000
    write(f"{OUT}/metatiles.bin",pack(new_meta));write(f"{OUT}/metatile_attributes.bin",pack(new_attrs))
    buf=io.BytesIO();target.save(buf,format="PNG");write(f"{OUT}/tiles.png",buf.getvalue())
    for i in range(16):
        if 7 <= i <= 12:
            bank = [0] + banks[i-7]
            rgb = [f"{(v&31)*8} {((v>>5)&31)*8} {((v>>10)&31)*8}" for v in bank+[0]*(16-len(bank))]
            data = ("JASC-PAL\r\n0100\r\n16\r\n"+"\r\n".join(rgb)+"\r\n").encode()
        else:
            data=(WESTERN/f"palettes/{i:02}.pal").read_bytes()
        write(f"{OUT}/palettes/{i:02}.pal",data)
    sections = {
        'src/data/tilesets/graphics.h': f'const u32 gTilesetTiles_{SYMBOL}[] = INCGFX_U32("{OUT}/tiles.png", ".4bpp.fastSmol");\nconst u16 gTilesetPalettes_{SYMBOL}[][16] = {{\n' + ''.join(f'    INCGFX_U16("{OUT}/palettes/{i:02}.pal", ".gbapal"),\n' for i in range(16)) + '};',
        'src/data/tilesets/metatiles.h': f'const u16 gMetatiles_{SYMBOL}[] = INCBIN_U16("{OUT}/metatiles.bin");\nconst u16 gMetatileAttributes_{SYMBOL}[] = INCBIN_U16("{OUT}/metatile_attributes.bin");',
        'src/data/tilesets/headers.h': f'const struct Tileset gTileset_{SYMBOL} = {{ .isCompressed=TRUE, .isSecondary=TRUE, .tiles=gTilesetTiles_{SYMBOL}, .palettes=gTilesetPalettes_{SYMBOL}, .metatiles=gMetatiles_{SYMBOL}, .metatileAttributes=gMetatileAttributes_{SYMBOL}, .callback=NULL }};',
        'include/tilesets.h': f'extern const struct Tileset gTileset_{SYMBOL};',
    }
    for path, body in sections.items():
        start, end = '// BEGIN HNS ROUTES 30 AND 31', '// END HNS ROUTES 30 AND 31'
        write(path, upsert((ROOT/path).read_text(),start,end,f'{start}\n#if !IS_FRLG\n{body}\n#endif\n{end}',externs=path.startswith('include/')))
