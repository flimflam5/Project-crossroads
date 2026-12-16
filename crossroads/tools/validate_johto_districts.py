"""Check regional IDs, tile behavior, animated tile reservations and repaired footprints."""
import json
import re
import struct
import subprocess
from pathlib import Path
from johto_original_maps import registered, DISTRICTS
from validate_johto_athletics import validate as athletics

ROOT = Path(__file__).resolve().parents[2]
BASE = '419539341213f470dab4fdde854c76604c09db51'


def load(path):
    return json.loads((ROOT/path).read_text())


def words(path):
    data = (ROOT/path).read_bytes()
    return struct.unpack(f'<{len(data)//2}H', data)


def tilesets():
    declarations = (ROOT/'src/data/tilesets/metatiles.h').read_text()
    paths = dict(re.findall(r'const u16 (gMetatileAttributes_\w+)\[\] = INCBIN_U16\("([^"]+)"\)', declarations))
    headers = (ROOT/'src/data/tilesets/headers.h').read_text()
    for key, body in re.findall(r'const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}', headers, re.S):
        ref = re.search(r'\.metatileAttributes\s*=\s*(\w+)', body)
        if ref and ref[1] in paths:
            path = Path(paths[ref[1]])
            yield key, (words(path), words(path.with_name('metatiles.bin')), 'Slateport' in body)


def validate():
    groups = load('data/maps/map_groups.json')
    old = json.loads(subprocess.check_output(['git','show',BASE+':data/maps/map_groups.json'], cwd=ROOT))
    assert groups['group_order'] == old['group_order']+[DISTRICTS]
    assert all(groups[key] == old[key] for key in old['group_order'])
    locations = registered(groups)
    atlas = load('crossroads/johto/atlas.json')
    assert list(locations.values()) == list(map(tuple, atlas['map_locations']))
    assert len(atlas['map_nodes']) == len(locations)
    assert all(0 <= node < len(atlas['nodes']) for node in atlas['map_nodes'])
    assert all('JohtoRoute'+str(i) in locations for i in range(29,49))
    manifest = load('crossroads/johto/manifest.json')
    assert set(locations) == {p['name'] for p in manifest['existing']+manifest['planned']}
    for p in manifest['planned']:
        if p['name'] in groups[DISTRICTS]:
            assert locations[p['name']] == (p['map_group'], p['map_num'])
    banks = dict(tilesets())
    layouts = {l['id']:l for l in load('data/layouts/layouts.json')['layouts']}
    count = 0
    for n in locations:
        m = load(f'data/maps/{n}/map.json')
        layout = layouts[m['layout']]
        w, h = layout['width'], layout['height']
        cells = words(layout['blockdata_filepath'])
        assert len(cells) == w*h
        count += w*h
        assets = [banks[layout[k+'_tileset']] for k in ('primary','secondary')]
        warps = {(e['x'],e['y']) for e in m['warp_events']}
        for i, b in enumerate(cells):
            point = i%w,i//w
            attrs, data, _ = assets[(b >> 9) & 1]
            index = b & 511
            assert index < len(attrs) and 8*(index+1) <= len(data), (n,point,hex(b))
            if assets[1][2]:
                # The engine replaces these four graphics during water animation.
                assert all(not 736 <= t & 1023 < 740 for t in data[8*index:8*index+8]), (n, point, 'reserved animation')
            if not b & 0xc00 and 0x60 <= attrs[index] & 255 <= 0x67:
                assert point in warps, (n,point,'walkable door or arrow without a warp')
        if n == 'GoldenrodCity':
            resident = m['object_events'][3]
            assert (resident['graphics_id'],resident['x'],resident['y']) == ('OBJ_EVENT_GFX_EXPERT_M',24,36)
            assert cells[36*w+24] & 0xfc00 == 0x3000
            for left, top, right, bottom, doors in ((18,32,24,35,{21}), (16,39,25,42,{20,21})):
                for y in range(top,bottom+1):
                    for x in range(left,right+1):
                        opening = y == bottom and x in doors
                        assert bool(cells[y*w+x]&0xc00) != opening and ((x,y) in warps) == opening, (n,x,y)
        if n == 'VioletCity':
            leaves = {(63,53),(63,54),(62,53)}
            assert {(e['x'],e['y']) for e in m['coord_events'] if e['script']=='HgssViolet_EastEnter'} == leaves
            assert {(e['x'],e['y']) for e in m['warp_events'] if e['dest_map']=='MAP_VIOLET_CITY_EAST_GATE'} == leaves
            assert (62,54) not in warps and cells[w*54+62] & 0xfc00 == 0x3000
    from validate_johto_edges import check_edges
    check_edges([load(f"data/maps/{n}/map.json") for n in locations], layouts, banks, words)
    athletics()
    print(f'{count} map cells on {len(locations)} maps passed terrain and active threshold checks.')


if __name__ == '__main__':
    validate()
