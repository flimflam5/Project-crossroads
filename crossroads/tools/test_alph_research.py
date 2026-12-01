#!/usr/bin/env python3
"""Check the Research Center against HGSS geometry, registered outdoor art and live warps."""
from collections import deque
from pathlib import Path
import json
from build_alph_research import NAME, HEADER, ROOT, FOLDER
from prepare_hns_ruins_pockets import words


def load(name):
    return json.loads((ROOT/f'data/maps/{name}/map.json').read_text())


def test():
    outside, lab = load('RuinsOfAlph'), load(NAME)
    old = json.loads((ROOT/'crossroads/donor/hns-ruins-research/110_D24R0101.json').read_text())
    hall, research = old['warps'][8], old['warps'][10]
    entry = outside['warp_events'][6]
    assert entry['dest_map'] == HEADER and entry['dest_warp_id'] == '0'
    assert [e['dest_map'] for e in outside['warp_events'][2:6]] == ['MAP_RUINS_OF_ALPH_HALL_ENTRANCE'] + ['MAP_JOHTO_ROUTE32_ALPH_GATE'] * 3
    assert (entry['x']-outside['warp_events'][2]['x'],entry['y']-outside['warp_events'][2]['y']) == (research['x']-hall['x'],research['z']-hall['z']) == (11,1)
    assert [(e['x'],e['y'],e['dest_map'],e['dest_warp_id']) for e in lab['warp_events']] == [(4,12,'MAP_RUINS_OF_ALPH','6')]
    data = words(ROOT/f'data/layouts/{NAME}/map.bin'); attrs=words(ROOT/f'{FOLDER}/metatile_attributes.bin')
    hg = json.loads((ROOT/'crossroads/hgss/canonical_events/ruins-research-geometry.json').read_text())[HEADER]
    perms = hg['chunks'][0]['permissions'];floor = {(x,y) for y in range(14) for x in range(13) if not perms[y*32+x]&0x8000}
    assert {(i%13,i//13) for i,v in enumerate(data) if not v&0xc00} == floor
    assert [(i%13,i//13) for i,v in enumerate(data) if attrs[v&1023]&255] == [(4,12)]
    assert attrs[data[12*13+4]&1023]&255==0x65
    p=words(ROOT/'data/layouts/HgssRuinsOfAlph/map.bin');a=words(ROOT/'data/tilesets/secondary/hgss_ruins_public/metatile_attributes.bin')
    # The historical 40×36 art remains available to old save migration tests.
    door=(25,16);x,y=door
    from validate_alph_public import validate
    validate(outside)
    assert a[(p[y*40+x]&1023)-512]&255==0x60
    assert {(xx,yy) for yy in range(y-3,y+1) for xx in range(x-3,x+4) if not p[yy*40+xx]&0xc00}=={door}
    assert all(not p[(y+1)*40+i]&0xc00 for i in range(x-3,x+4))
    objects={(o['x'],o['y']) for o in lab['object_events']};assert len(objects)==3
    assert objects == {(o['x'],o['z']) for o in hg['objects']}
    markers = {(e['x'],e['y']) for e in lab['bg_events']};assert markers=={(3,3),(10,3),(11,3)}
    start=(4,12);q=deque([start]);reachable={start}
    while q:
        x,y=q.popleft()
        for point in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if point in floor-objects-reachable:
                reachable.add(point);q.append(point)
    assert reachable == floor-objects
    for x,y in objects|markers:assert {(x-1,y),(x+1,y),(x,y-1),(x,y+1)}&reachable
    print('Research Center HGSS floor, GBA art/collision, six inspect/talk positions and public door data pass.')

if __name__=='__main__':test()
