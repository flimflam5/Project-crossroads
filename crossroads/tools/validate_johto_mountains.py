"""Validate original eastern mountain assets and their live map contracts."""

from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import struct

from build_johto_mountains import ART, CAVERNS, OWNED, ROUTES, ROOT, UPPER_ROUTE46_LAYOUT
from ledger_mountain_tiles import ASSETS, IDS
from ledger_silver_spur import RIDGE, FIRST, SECOND, RIDGE_OFFSET

def load(path):
    return json.loads((ROOT/path).read_text())


def words(path):
    data = (ROOT/path).read_bytes()
    return struct.unpack(f'<{len(data)//2}H', data)


def adjacent(x, y):
    return ((x+1,y),(x-1,y),(x,y+1),(x,y-1))


def flood(nodes, start):
    known = {start}
    queue = deque([start])
    while queue:
        for p in adjacent(*queue.popleft()):
            if p in nodes and p not in known:
                queue.append(p)
                known.add(p)
    return known


def main():
    contract = json.loads((ART/'contract.json').read_text())
    for name, digest in contract['art'].items():
        assert sha256((ART/name).read_bytes()).hexdigest() == digest, name
    groups = load('data/maps/map_groups.json')
    layouts = {x['id']:x for x in load('data/layouts/layouts.json')['layouts']}
    all_headers = {n:load(f'data/maps/{n}/map.json') for k in groups if k.startswith('gMapGroup_Crossroads')
                   for n in groups[k]}
    by_code = {m['id']:m for m in all_headers.values()}
    mountain_assets = 'data/tilesets/secondary/ledger_mountain'
    attributes = words(f'{mountain_assets}/metatile_attributes.bin')
    assert len(ASSETS) == len(attributes)
    assert {v & 255 for v in attributes} == {0,2,0x20,0x3b,0x60,0x61,0x65}
    assert all(v>>12==1 for v in attributes), 'Floor overlays must not hide Joe'
    for n in OWNED:
        expected=contract['maps'].get(n)
        header=all_headers[n]
        if expected:
            group_name=groups['group_order'][expected['map_group']]
            assert groups[group_name][expected['map_number']]==n, n
        layout=layouts[header['layout']]
        w,h=(layout[dim] for dim in ('width','height'))
        if expected:
            assert (w,h)==(expected['width'],expected['height']),n
            assert header['id']==expected['name'], n
            edges=expected['connections']
            if n=='JohtoRoute45':
                edges=edges+[dict(direction='right',map=all_headers[RIDGE]['id'],offset=RIDGE_OFFSET)]
            assert header['warp_events']==expected['warps'] and header['connections']==edges,n
        else:
            footprints={RIDGE:(32,28,1),FIRST:(30,24,2),SECOND:(26,20,1)}
            assert (w,h,len(header['warp_events']))==footprints[n],n
        if n=='JohtoRoute46':
            assert layout['id']==UPPER_ROUTE46_LAYOUT and 'LAYOUT_HGSS_ROUTE46_GATE_APPROACH' in layouts
        original_tileset=layout['secondary_tileset']=='gTileset_LedgerMountain'
        actual=words(layout['blockdata_filepath'])
        def tile(p):
            x,y=p
            return actual[y*w+x]
        def behaviour(p):
            value=tile(p)&1023
            return attributes[value-512]&255 if original_tileset and value>=512 else 0
        public={(i%w,i//w) for i,t in enumerate(actual) if t&0xfc00==0x3000}
        occupied={(e['x'],e['y']) for e in header['object_events']}
        public-=occupied
        for x,y in occupied:
            assert tile((x,y))&0xfc00==0x3000,(n,'blocked actor',(x,y))
        dry={p for p in public if behaviour(p)!=0x20}
        assert flood(dry,min(dry))==dry,(n,'isolated dry floor')
        for event in header['object_events']+header['bg_events']:
            assert dry.intersection(adjacent(event['x'],event['y'])),(n,'no public interaction apron',event)
        active={(e['x'],e['y']) for e in header['warp_events']}
        for local,e in enumerate(header['warp_events']):
            p=(e['x'],e['y'])
            assert p not in occupied,(n,'door blocked by actor',p)
            assert (dry & set(adjacent(*p))) - active, (n, 'no usable doorway approach', local)
            dest=by_code[e['dest_map']]
            back=dest['warp_events'][int(e['dest_warp_id'])]
            assert back['dest_map']==header['id'],(n,'nonreciprocal route',local)
            if original_tileset:
                assert behaviour(p) in (0x60,0x61,0x65),(n,'door art has wrong behavior',p)
        if original_tileset:
            assert {p for p in public if behaviour(p) in (0x60,0x61,0x65)}==active,n
        if n.startswith('IcePath'):
            assert len(public-dry)>=25,(n,'sliding ice omitted')
        print(n, len(dry), 'connected dry positions,', len(active), 'reciprocal thresholds')
    # Every accessible side of the dry ridge connects to the same facing lane.
    for source, dest in (('JohtoRoute44','MahoganyTown'),('JohtoRoute45','BlackthornCity'),
                        ('JohtoRoute45','JohtoRoute46'),(RIDGE,'JohtoRoute45')):
        a,b=all_headers[source],all_headers[dest]
        seam=next(edge for edge in a['connections'] if edge['map']==b['id'])
        la,lb=[layouts[m['layout']] for m in (a,b)]
        wa,ha,wb,hb=la['width'],la['height'],lb['width'],lb['height']
        cells_a,cells_b=[words(l['blockdata_filepath']) for l in (la,lb)]
        d=seam['direction']; offset=seam['offset']
        cross=0
        for axis in range(ha if d=='left' else wa):
            other=axis-offset
            if not 0<=other<(hb if d=='left' else wb):
                continue
            pa=axis*wa if d=='left' else axis+(ha-1)*wa if d=='down' else axis
            pb=other*wb+wb-1 if d=='left' else other if d=='down' else other+(hb-1)*wb
            if cells_a[pa]&0xfc00==cells_b[pb]&0xfc00==0x3000:
                cross+=1
        assert cross==3,(source,dest,cross)
    gym=all_headers['BlackthornCity']
    area=layouts[gym['layout']]
    actual=words(area['blockdata_filepath'])
    approved=words('crossroads/johto/mountain-foundation/BlackthornCity.bin')
    for y in range(11,18):
        assert actual[y*48+21:y*48+29]==approved[y*48+21:y*48+29],('Gym graphic touched',y)
    print('Original eastern layout contracts, regional seams and terrain behavior PASS')

if __name__=='__main__':
    main()
