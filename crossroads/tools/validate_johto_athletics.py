"""Independent footprint, metatile, public-floor and event checks for the park district."""
import json
from pathlib import Path

from build_johto_athletics import CITY, PARK_ROAD, PARK, CITY_GATE, PARK_GATE, GROUNDS, DOME, GALLERY, TRACK, OWNED
from johto_original_maps import registered
from validate_johto_forest import read_header, visit, near, unpack

ROOT = Path(__file__).resolve().parents[2]
LINKS = (
    (CITY, (22, 8), CITY_GATE, (5, 11)),
    (CITY, (23, 8), CITY_GATE, (6, 11)),
    (PARK_ROAD, (10, 27), CITY_GATE, (5, 2)),
    (PARK_ROAD, (11, 6), PARK_GATE, (7, 11)),
    (PARK, (11, 29), PARK_GATE, (12, 2)),
    (PARK_GATE, (3, 2), GROUNDS, (22, 18)),
    (GROUNDS, (15, 11), DOME, (10, 14)),
    (GROUNDS, (16, 11), DOME, (11, 14)),
    (DOME, (3, 2), TRACK, (11, 17)),
    (DOME, (18, 2), GALLERY, (10, 11)),
)


def validate():
    maps = {n:read_header(n) for n in (*OWNED, CITY, PARK_ROAD, PARK)}
    layouts = {l['id']:l for l in json.loads((ROOT/'data/layouts/layouts.json').read_text())['layouts']}
    index = registered(json.loads((ROOT/'data/maps/map_groups.json').read_text()))
    lookup = {
        n:unpack((ROOT/layouts[m['layout']]['blockdata_filepath']).read_bytes())
        for n,m in maps.items()
    }

    def cell(name, point):
        layout = layouts[maps[name]['layout']]
        x, y = point
        assert 0 <= x < layout['width'] and 0 <= y < layout['height']
        return lookup[name][y * layout['width'] + x]

    def fixture(name, point):
        return [e for e in maps[name]['warp_events'] if (e['x'], e['y']) == point]

    def edge(src, src_xy, dst, dst_xy):
        departure, = fixture(src, src_xy)
        destination, = fixture(dst, dst_xy)
        assert departure['dest_map'] == maps[dst]['id']
        assert maps[dst]['warp_events'][int(departure['dest_warp_id'])] == destination
        assert cell(src, src_xy) >> 10 == 12

    for src, src_xy, dst, dst_xy in LINKS:
        edge(src, src_xy, dst, dst_xy)
        edge(dst, dst_xy, src, src_xy)

    # Raised glass vault is stepped at both shoulders. A stray invisible
    # collision in a corner or a gap in a rib should fail independently.
    for j, inset in enumerate((2, 1, 0, 0, 0, 0)):
        for i in range(12):
            blocked = inset <= i < 12-inset and (i,j) not in ((5,5), (6,5))
            assert bool(cell(GROUNDS, (10+i,6+j)) & 0xC00) == blocked
    for name, ox, oy in ((PARK_ROAD, 9, 25), (PARK_ROAD, 10, 4), (PARK, 10, 27), (GROUNDS,21,16)):
        for i in range(9):
            t = cell(name, (ox+i%3, oy+i//3))
            assert t == (0x3000 if i == 7 else 0x400) | (0x3DF+i)
    assert all(cell(PARK_ROAD, (x,y)) >> 10 == 12 for x in (2,3) for y in range(6,14))
    assert all(cell(PARK_ROAD, (x,7)) == 0x1170 for x in range(5,10))
    assert cell(CITY, (22, 8)) == cell(CITY, (35, 8))
    assert cell(CITY, (23, 8)) == cell(CITY, (36, 8))

    def attributes(prefix):
        return unpack((ROOT/'data/tilesets'/prefix/'metatile_attributes.bin').read_bytes())

    indoor = attributes('primary/ledger_athletics')
    outside = attributes('secondary/ledger_athletics')
    general = attributes('primary/general')
    project_city = attributes('secondary/western_city')
    assert len(indoor) == len(outside) == 512
    # No extra latent teleports on open ground or furniture.
    count = 0
    for name in OWNED:
        assert index[name][0] == 77
        m = maps[name]
        layout = layouts[m['layout']]
        w, h = layout['width'], layout['height']
        assert w*h == len(lookup[name])
        points = {(x,y) for y in range(h) for x in range(w)}
        dry = {p for p in points if cell(name, p) >> 10 == 12}
        objects = {(a['x'], a['y']) for a in m['object_events']}
        entries = {(a['x'], a['y']) for a in m['warp_events']}
        boards = {(a['x'], a['y']) for a in m['bg_events']}
        assert entries | objects <= dry and not (entries & objects) and not (boards & dry)
        assert len(entries) == sum(name in (a,c) for a,b,c,d in LINKS)
        public = dry - objects - entries
        reached = visit(public, min(public))
        assert public == reached, (name, sorted(public - reached))
        for p in entries | objects | boards:
            assert any(q in public for q in near(p)), (name,p,'no approach')
        for p in dry:
            t = cell(name, p) & 1023
            bank = indoor if name != GROUNDS else general if t < 512 else outside
            assert name == GROUNDS or t < 512
            behavior = bank[t % 512] & 255
            if p in entries:
                assert behavior in (0x60, 0x61, 0x65), (name, p, behavior)
                if behavior == 0x65:
                    assert p[1] == h-1 and (p[0], p[1]-1) in public
            else:
                assert behavior == 0, (name, p, behavior)
        count += len(public)
    assert outside[0x1E6] == project_city[0x1E6]
    assert indoor[cell(DOME, (16,9)) & 1023] & 255 == 0x80
    assert {(e['x'], e['y']) for e in maps[TRACK]['bg_events']} == {(4,13),(4,5),(19,5),(19,13)}
    track_script = (ROOT/'data/maps'/TRACK/'scripts.inc').read_text()
    assert all(f'BLPark_Post{i}::' in track_script for i in range(1,5))
    assert not any(keyword in track_script for keyword in ('giveitem', 'givemon', 'setflag', 'VAR_CROSSROADS'))
    print(f'Athletic district verified {len(OWNED)} maps, {len(LINKS)} paired thresholds and {count} connected public tiles.')
    return set(OWNED)


if __name__ == '__main__':
    validate()
