"""Guard the three scoped WesternInteriors BG1 repairs and counter behavior."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT/'data/tilesets/secondary/western_interiors'
TARGETS = {0x222:0, 0x305:0x80, 0x319:0}


def verify():
    attributes = bytearray((BANK/'metatile_attributes.bin').read_bytes())
    for tile, original in TARGETS.items():
        offset = (tile-512)*2
        assert struct.unpack_from('<H',attributes,offset)[0] == original | 0x1000, hex(tile)
        struct.pack_into('<H',attributes,offset,original)
    assert hashlib.sha256(attributes).hexdigest() == 'ee76956baf4859f4e7006f2f91452c0a7faa2a1a0cbb43bf5e318a6a8f62c7d1'
    assert hashlib.sha256((BANK/'metatiles.bin').read_bytes()).hexdigest() == 'd471de9638f22e52825e23a691945d26775b04ced9fb54f9ae22749e9f3f4078'
    usage = Counter()
    rooms = set()
    for layout in json.loads((ROOT/'data/layouts/layouts.json').read_text())['layouts']:
        if layout['secondary_tileset'] != 'gTileset_WesternInteriors':
            continue
        data = (ROOT/layout['blockdata_filepath']).read_bytes()
        for index,(word,) in enumerate(struct.iter_unpack('<H',data)):
            tile = word&1023
            if tile in TARGETS:
                assert word == tile|0x400, (layout['id'],index,'Unexpected walkable furniture')
                usage[tile] += 1
                rooms.add(layout['id'])
    assert set(usage) == set(TARGETS)
    print('WesternInteriors placement, layer and preserved behavior PASS',len(rooms),'rooms,',sum(usage.values()),'fixtures')
    return usage


if __name__=='__main__':
    verify()
