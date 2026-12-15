#!/usr/bin/env python3
"""Independent Safari field checks for all 54 walking lanes, dry land and shoreline."""

import json
from pathlib import Path

from build_johto_habitats import OWNED, ENTRANCE
from validate_safari_coast import ATTRIBUTES, adjacent, geometry, unpack

ROOT = Path(__file__).resolve().parents[2]
# One entry per physical trail, from south to north or west to east.
VERTICAL = (
    ('Wetlands', 'Plains', 20, 16),
    ('Swamp', 'Marshland', 21, 21),
    ('Marshland', 'Wasteland', 11, 11),
    ('Wasteland', 'Desert', 17, 17),
    ('Plains', 'Forest', 13, 13),
    ('Forest', 'Savannah', 21, 21),
    ('Savannah', 'Peak', 13, 13),
    ('Meadow', 'Wetland', 18, 18),
    ('Wetland', 'RockyBeach', 12, 12),
    ('RockyBeach', 'Mountain', 20, 20),
)
HORIZONTAL = (
    ('Swamp', 'Plains', 16),
    ('Plains', 'Meadow', 11),
    ('Marshland', 'Forest', 14),
    ('Forest', 'Wetland', 11),
    ('Wasteland', 'Savannah', 15),
    ('Savannah', 'RockyBeach', 10),
    ('Desert', 'Peak', 11),
    ('Peak', 'Mountain', 15),
)


def lanes():
    for lower, upper, x, xx in VERTICAL:
        for i in (-1, 0, 1):
            yield 'Safari'+lower, (x+i, 0), 'Safari'+upper, (xx+i, 25), 'up'
    for left, right, y in HORIZONTAL:
        for i in (-1, 0, 1):
            yield 'Safari'+left, (31, y+i), 'Safari'+right, (0, y+i), 'right'


def verify_terrain(name, words, attributes, actors):
    water, dry = set(), set()
    trees = (0x5D4, 0x5D5, 0x5DC, 0x5DD, 0x7E8, 0x7E9)
    offsets = (0, 1, 32, 33, 64, 65)
    ridges = set()
    for i, word in enumerate(words):
        xy = i % 32, i // 32
        if word in (0x468, 0x480):
            j = i+1
            while words[j] == word+1:
                j += 1
            assert j // 32 == i // 32 and words[j] == word+2, (name, xy, 'cut ridge top')
            width = j-i+1
            row = i
            while True:
                assert row+width <= len(words), (name, xy, 'open ridge')
                edge = word if row == i else 0x470 if words[row] == 0x470 else word+16
                assert tuple(words[row:row+width]) == (edge,) + (edge+1,)*(width-2) + (edge+2,), (
                    name, xy, 'partial ridge', row // 32)
                ridges.update(range(row, row+width))
                if edge == word+16:
                    break
                row += 32
        if 0x468 <= word <= 0x492:
            assert i in ridges, (name, xy, 'detached ridge fragment')
        if word in trees:
            trunk = i-offsets[trees.index(word)]
            assert 0 <= trunk <= len(words)-66 and trunk % 32 != 31
            assert tuple(words[trunk+d] for d in offsets) == trees, (name, xy, 'partial tree')
        tile = word & 1023
        attr = attributes[int(tile >= 512)][tile % 512]
        if word & 0xC00:
            assert word in trees or word in {0x4C6, 0x403, 0x4E0, 0x4BD} or 0x468 <= word <= 0x492, (
                name, xy, 'unexpected solid tile', hex(word))
        elif word >> 12 == 1:
            assert attr & 0xFF == 0x15, (name, xy, hex(word), 'water without Surf behavior')
            water.add(xy)
        else:
            assert word >> 12 == 3 and attr & 0xFF in (0, 2), (name, xy, hex(word))
            dry.add(xy)
    assert actors <= dry, (name, 'visitor in water or on collision')
    dry -= actors
    while water:
        points = [water.pop()]
        banks = set()
        for point in points:
            for other in adjacent(point):
                if other in water:
                    water.remove(other)
                    points.append(other)
                if other in dry:
                    banks.add(other)
        assert len(banks) > 1, (name, 'no safe Surf return', points)


def validate(root=ROOT):
    def read(path):
        return json.loads((root/path).read_text())
    layouts = {item['id']: item for item in read('data/layouts/layouts.json')['layouts']}
    groups = read('data/maps/map_groups.json')
    district = groups['gMapGroup_CrossroadsJohtoDistricts']
    assert [n for n in district if n in OWNED] == list(OWNED)
    records = {name: read(f'data/maps/{name}/map.json') for name in (*OWNED, ENTRANCE)}
    attrs = {key: unpack((root/'data/tilesets'/path/'metatile_attributes.bin').read_bytes())
             for key, path in ATTRIBUTES.items()}
    words = {}
    expected = {name: set() for name in records}
    for name, item in records.items():
        layout = layouts[item['layout']]
        words[name] = unpack((root/layout['blockdata_filepath']).read_bytes())
        if name == ENTRANCE:
            continue
        assert (layout['width'], layout['height']) == (32, 26)
        assert unpack((root/layout['border_filepath']).read_bytes()) == (0x4C6,)*4
        assert not item['warp_events'] and not item['coord_events']
        assert len(item['object_events']) == len(item['bg_events']) == 1
        actor, board = item['object_events'][0], item['bg_events'][0]
        script = (root/f'data/maps/{name}/scripts.inc').read_text()
        assert words[name][board['y']*32+board['x']] == 0x403
        assert actor['script']+'::' in script and board['script']+'::' in script
        assert actor['trainer_type'] == 'TRAINER_TYPE_NONE' and actor['flag'] == '0'
        geometry(root, name, item, layout, {}, words[name], (32, 26), attrs)
        verify_terrain(name, words[name], (attrs['gTileset_General'], attrs['gTileset_WesternCity']),
                       {(actor['x'], actor['y'])})
    assert len({words[n] for n in OWNED}) == 12
    for a, (x, y), b, (xx, yy), direction in lanes():
        reverse = 'down' if direction == 'up' else 'left'
        offset = x-xx if direction == 'up' else y-yy
        assert dict(map=records[b]['id'], direction=direction, offset=offset) in records[a]['connections']
        assert dict(map=records[a]['id'], direction=reverse, offset=-offset) in records[b]['connections']
        for name, point, move in ((a, (x, y), 40 if a == ENTRANCE else 32 if direction == 'up' else -1),
                                  (b, (xx, yy), -32 if direction == 'up' else 1)):
            expected[name].add(point)
            idx = point[1] * (40 if name == ENTRANCE else 32) + point[0]
            assert words[name][idx] == words[name][idx+move] == 0x3121, (name, point)
    for name in records:
        w = 40 if name == ENTRANCE else 32
        edge = {(i % w, i // w) for i, word in enumerate(words[name])
                if not word & 0xC00 and (i//w == 0 if name == ENTRANCE
                                         else i % w in (0, 31) or i // w in (0, 25))}
        assert edge == expected[name], (name, edge ^ expected[name])
        if name != ENTRANCE:
            assert len(records[name]['connections']) * 3 == len(edge)
    print('Safari walk geometry passed for 12 habitats, 54 paired lanes, tree stamps and Surf returns.')


if __name__ == '__main__':
    validate()
