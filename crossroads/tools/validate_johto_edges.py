"""Check neighboring blocks exposed to a different bank through the GBA viewport."""
from functools import lru_cache
from pathlib import Path
from PIL import Image
from ledger_coast_edge import DIR, LAND, CITY, STAMPS

ROOT = Path(__file__).resolve().parents[2]


def check_edges(maps, layouts, banks, words):
    def metatile(pair, tile):
        attrs, rows, _ = banks[pair[tile >> 9]]
        i = tile & 511
        return (attrs[i], rows[8*i:8*i+8]) if i < len(attrs) else None

    world = {}
    for m in maps:
        layout = layouts[m['layout']]
        pair = layout['primary_tileset'], layout['secondary_tileset']
        world[m['id']] = (layout['width'], layout['height'], words(layout['blockdata_filepath']),
                          pair, m['connections'] or ())

    # A full frame can show seven adjacent columns plus five adjacent rows.
    # Include water and disconnected free cells as conservative camera positions.
    seen = tested = 0
    for name, (w, h, cells, pair, edges) in world.items():
        for edge in edges:
            seen += 1
            target = edge['map']
            width, height, blocks, neighbor, _ = world[target]
            dx, dy = {'left':(-width,edge['offset']), 'right':(w,edge['offset']),
                      'up':(edge['offset'],-height), 'down':(edge['offset'],h)}[edge['direction']]
            for y in range(max(0,-5-dy),min(height,h+5-dy)):
                for x in range(max(0,-7-dx),min(width,w+7-dx)):
                    xx, yy = x+dx, y+dy
                    if not any(not cells[j*w+i] & 0xc00
                               for j in range(max(0,yy-5), min(h,yy+6))
                               for i in range(max(0,xx-7), min(w,xx+8))):
                        continue
                    tested += 1
                    tile = blocks[y*width+x] & 1023
                    a, b = metatile(pair,tile), metatile(neighbor,tile)
                    assert a and b and a[0]==b[0],(name,target,x,y,hex(tile),'bank bounds or attributes')
                    if a[1] != b[1]:
                        # Each deliberate alias also has exact graphics checks.
                        assert ((name,target)==('MAP_JOHTO_ROUTE40','MAP_OLIVINE_CITY') and tile in STAMPS
                                or (name,target)==('MAP_JOHTO_ROUTE44','MAP_MAHOGANY_TOWN')
                                and tile in (0x3ca,0x3ce,0x3d2)),(name,target,x,y,hex(tile),'incompatible tiles')
    assert seen >= 96
    print(f'{tested} visible neighboring blocks on {seen} directed connections passed bank checks.')

    @lru_cache(None)
    def sheet(path):
        return Image.open(ROOT/path/'tiles.png')

    def graphic(path, word):
        x, y = word%16*8, (word%512)//16*8
        return sheet(path).crop((x,y,x+8,y+8)).tobytes()

    coast = world['MAP_JOHTO_ROUTE40'][3]
    town = world['MAP_OLIVINE_CITY'][3]
    ref = (ROOT/'src/data/tilesets/graphics.h').read_text().split('gTilesetPalettes_LedgerCoastEdge[][16] = {')[1].split('};')[0]
    assert 'bl_gym_olivine/palettes/12.pal' in ref and 'bl_gym_olivine/palettes/09.pal' in ref
    for tile in STAMPS:
        attrs, refs = metatile(coast,tile)
        old, src = metatile(town,tile)
        assert attrs == old
        for a,b in zip(refs,src):
            assert (a ^ b) & 0xfc00 == 0
            if b & 1023 in (0x1c6,0x1c7):
                assert a == b  # Keep live animated water.
            else:
                assert a & 512 and not 736 <= a & 1023 < 740
                assert graphic(DIR,a) == graphic(CITY if b & 512 else LAND,b)
    for tile in (0x202,0x336):
        assert metatile(coast,tile)==metatile(world['MAP_FRONTIER_PROMENADE'][3],tile)
