#!/usr/bin/env python3
"""Check generated Safari geometry, hitboxes, dry routes and historical indices."""

import argparse
import json
import struct
import subprocess
from collections import deque
from copy import deepcopy
from pathlib import Path

from build_johto_habitats import trailhead
from build_johto_tidelands import tower_approach
from build_johto_safari import EXISTING, HEALS, NEW, OWNED, SEAMS, install

ROOT = Path(__file__).resolve().parents[2]
BASE = '189325b4ed2b00ce86f36b7bf2413ad5faf32459'
ATTRIBUTES = {
    'gTileset_General': 'primary/general',
    'gTileset_Building': 'primary/building',
    'gTileset_WesternCity': 'secondary/western_city',
    'gTileset_WesternInteriors': 'secondary/western_interiors',
    'gTileset_Cave': 'secondary/cave',
    'gTileset_PokemonCenter': 'secondary/pokemon_center',
    'gTileset_Shop': 'secondary/shop',
}
DOORS = {
    'JohtoRoute47': (0x60,) * 6,
    'CliffEdgeGate_1F': (0x65, 0x65),
    'CliffCave_1F': (0x61, 0x65, 0x61),
    'CliffCave_2F': (0x61, 0x65),
    'SafariZoneGate': (0x60, 0x69, 0x69),
    'SafariReception': (0x65,),
    'SafariWetlands': (0x60,),
    'SafariFieldStation': (0x65,),
    'CliffObservatory_1F': (0x65, 0x61),
    'CliffObservatory_2F': (0x61,),
    'SafariGateClinic': (0x65, 0x65),
    'SafariGateMart': (0x65, 0x65),
}
WARP_BEHAVIORS = set(range(0x60, 0x6F))
COUNTERS = {'SafariGateClinic': ((7, 3), (7, 4)), 'SafariGateMart': ((2, 3), (3, 3))}
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def adjacent(point):
    x, y = point
    return [(x + dx, y + dy) for dx, dy in DIRECTIONS]


def coordinates(event):
    return event['x'], event['y']


def unpack(payload):
    return struct.unpack(f'<{len(payload) // 2}H', payload)


def old_json(path):
    return json.loads(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT))


def geometry(root, name, record, layout, peer_by_id, words, size, attributes):
    w, h = size
    thresholds = {coordinates(event) for event in record['warp_events']}
    actors = {coordinates(event) for event in record['object_events']}
    signs = {coordinates(event) for event in record['bg_events']}
    if layout['secondary_tileset'] == 'gTileset_WesternInteriors':
        assert 0x3220 in words, (name, 'continuous interior flooring is missing')
        assert 0x3223 not in words, (name, 'striped background returned')
        assert 0x0600 not in words, (name, 'magenta background returned')
    if layout['secondary_tileset'] == 'gTileset_Cave':
        assert 0x0645 in words and 0x0600 not in words, (name, 'incorrect cave background')
        border = unpack((root / layout['border_filepath']).read_bytes())
        assert border == (0x0645,) * 4, (name, 'cave border differs from the opaque background')
    behaviors = {}
    open_land = set()
    for i, word in enumerate(words):
        point = (i % w, i // w)
        tile = word & 0x03FF
        bank = 'primary_tileset' if tile < 0x0200 else 'secondary_tileset'
        behavior = attributes[layout[bank]][tile & 0x01FF] & 0xFF
        behaviors[point] = behavior
        if behavior in WARP_BEHAVIORS:
            assert point in thresholds, (name, point, 'stray doorway behavior', behavior)
        if word >> 12 == 3 and not word & 0x0C00:
            open_land.add(point)
        if tile in {0x1D4, 0x1D5, 0x1DC, 0x1DD, 0x3E8, 0x3E9}:
            assert word & 0x0C00, (name, point, 'tree fragment lacks collision')
        if layout['secondary_tileset'] == 'gTileset_WesternInteriors' and tile in {0x36A, 0x36B, 0x372, 0x373}:
            assert word & 0x0C00, (name, point, 'desk lacks collision')
    assert actors <= open_land, (name, actors - open_land)
    service = COUNTERS.get(name)
    floor = open_land - thresholds - actors
    seen = set()
    if service:
        counter, customer = service
        assert behaviors[counter] == 0x80 and customer in floor
    else:
        customer = min(floor)
    queue = deque([customer])
    while queue:
        point = queue.popleft()
        if point not in seen:
            seen.add(point)
            queue.extend(p for p in adjacent(point) if p in floor and p not in seen)
    if not service:
        assert seen == floor, (name, 'isolated dry tiles', floor - seen)
        for point in signs | actors:
            assert any(neighbor in seen for neighbor in adjacent(point)), (name, point)
    assert len(record['warp_events']) == len(DOORS.get(name, ()))
    for index, (event, expected) in enumerate(zip(record['warp_events'], DOORS.get(name, ()))):
        x, y = coordinates(event)
        assert not words[y * w + x] & 0x0C00 and behaviors[x, y] == expected, (name, event)
        faces = {(u, v) for u, v in adjacent((x, y)) if (u, v) in seen}
        allowed = {(x, y + 1)} if expected in (0x60, 0x69) else {(x, y - 1)}
        if service:
            assert allowed <= faces, (name, event, faces)
        elif expected == 0x61:
            assert len(faces) >= 2, (name, event, faces)
        else:
            assert faces == allowed, (name, event, faces)
        other = peer_by_id[event['dest_map']]
        reciprocal = other['warp_events'][int(event['dest_warp_id'])]
        assert reciprocal['dest_map'] == record['id']
        expected_index = 0 if service else index
        assert int(reciprocal['dest_warp_id']) == expected_index
    script = (root / f'data/maps/{name}/scripts.inc').read_text()
    for event in record['object_events'] + record['bg_events']:
        if event['script'].startswith(f'Johto_{name}_Coast'):
            assert f'{event["script"]}::' in script, (name, event)


def validate(root):
    def read(path):
        return json.loads((root / path).read_bytes())

    layouts_path = 'data/layouts/layouts.json'
    groups_path = 'data/maps/map_groups.json'
    layouts = read(layouts_path)['layouts']
    by_layout = {item['id']: item for item in layouts}
    groups = read(groups_path)
    historic = old_json(groups_path)
    for group in ('gMapGroup_CrossroadsOlivine', 'gMapGroup_CrossroadsJohtoExpansion'):
        assert groups[group][:len(historic[group])] == historic[group], group
    assert [n for n, _ in NEW] == [n for n in OWNED if all(n not in historic[group] for group in historic)]
    old_layouts = old_json(layouts_path)['layouts']
    assert [r['id'] for r in layouts][:len(old_layouts)] == [r['id'] for r in old_layouts]
    names = (*OWNED, 'CianwoodCity', 'LedgerEmbeddedTower_1F', 'CliffCave_3F')
    records = {name: read(f'data/maps/{name}/map.json') for name in names}
    peer_by_id = {record['id']: record for record in records.values()}
    attrs = {key: unpack((root / 'data/tilesets' / path / 'metatile_attributes.bin').read_bytes())
             for key, path in ATTRIBUTES.items()}
    seeds = {}
    for name in EXISTING:
        before = old_json(f'data/maps/{name}/map.json')
        after = records[name]
        for stable in ('id', 'layout', 'music', 'region_map_section', 'connections', 'map_type',
                       'weather', 'show_map_name'):
            expected = before[stable]
            if name == 'SafariWetlands' and stable == 'connections':
                expected = expected + [dict(map='MAP_SAFARI_PLAINS', direction='up', offset=4)]
            assert expected == after[stable], (name, stable)
        for event_type in ('warp_events', 'object_events', 'bg_events', 'coord_events'):
            for old_event, new_event in zip(before[event_type], after[event_type]):
                assert {k: v for k, v in old_event.items() if k != 'script'} == {
                    k: v for k, v in new_event.items() if k != 'script'}, (name, event_type)
            assert len(before[event_type]) <= len(after[event_type]), (name, event_type)
        seeds[name] = before
    size = {}
    raw = {}
    for name in OWNED:
        record = records[name]
        layout = by_layout[record['layout']]
        size[name] = (layout['width'], layout['height'])
        raw[name] = unpack((root / layout['blockdata_filepath']).read_bytes())
        geometry(root, name, record, layout, peer_by_id, raw[name], size[name], attrs)
    for a, (ax, ay), b, (bx, by), tile in SEAMS:
        wa, ha = size[a]
        wb, hb = size[b]
        assert ay == 0 and by == hb - 1
        for name, w, dry_y, inner_y, lane in ((a, wa, ay, ay + 1, ax), (b, wb, by, by - 1, bx)):
            top = raw[name][dry_y * w: (dry_y + 1) * w]
            assert [x for x, word in enumerate(top) if not word & 0x0C00] == list(range(lane, lane + 3))
            assert top[lane:lane + 3] == (tile,) * 3
            assert all(raw[name][inner_y * w + x] >> 12 == 3 for x in range(lane, lane + 3))
    heal_locations = read('src/data/heal_locations.json')['heal_locations']
    assert all(heal in heal_locations for heal in HEALS)
    # Compare tracked products with a fresh generation from an immutable source.
    generated = {}
    private_layouts = deepcopy(layouts)
    private_lookup = {item['id']: item for item in private_layouts}
    scripts = install(seeds, dict(size), generated, private_layouts, private_lookup,
                      lambda path, payload: None, None)
    tower_approach(seeds, size, generated, lambda *args: None)
    trailhead(seeds['SafariWetlands'], generated['SafariWetlands'])
    for name in OWNED:
        assert records[name] == seeds[name] and list(raw[name]) == generated[name], name
        assert (root / f'data/maps/{name}/scripts.inc').read_text() == scripts[name], name
    from validate_safari_habitats import validate as validate_habitats
    validate_habitats(root)
    print('Safari coast: stable map/warp IDs, three three-lane seams, collision, dry paths and generated files pass')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    validate(parser.parse_args().root.resolve())
