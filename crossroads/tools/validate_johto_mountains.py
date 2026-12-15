"""Validate original eastern mountain assets and their live map contracts."""

from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import struct

from PIL import Image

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
    base = attributes[:len(ASSETS)]
    assert base == tuple(0x1000|behavior for palette,behavior in ASSETS.values())
    assert {v & 255 for v in base} == {0,2,0x20,0x3b,0x60,0x61,0x65}
    assert all(v>>12==1 for v in base), 'Floor overlays must not hide Joe'
    # Route 44 sees three blocks from the east edge of the Supply Office.
    # Confirm exact placements and that every unused slot stays empty.
    dest = ROOT/mountain_assets
    office = ROOT/'data/tilesets/secondary/bl_gym_mahogany'
    blocks = words(f'{mountain_assets}/metatiles.bin')
    assert len(attributes)==0x3D3-512 and len(blocks)==8*len(attributes)
    first = len(ASSETS)*4+512
    assert first==0x3B0
    for block in range(512+len(ASSETS),0x3D3):
        i=block-512
        if block in (0x3CA,0x3CE,0x3D2):
            start=first+1+block-0x3CA
            expected=(0x6000|first,)*4 + tuple(0xC000|v for v in range(start,start+4))
            assert attributes[i]==(0 if block==0x3CA else 0x1000)
            assert blocks[8*i:8*i+8]==expected,hex(block)
        else:
            assert attributes[i]==0 and not any(blocks[8*i:8*i+8]),hex(block)
    for src,dst in ((6,6),(9,12)):
        assert (office/f'palettes/{src:02}.pal').read_bytes()==(dest/f'palettes/{dst:02}.pal').read_bytes()
    def pixels(image,tile):
        x,y=tile%16*8,(tile-512)//16*8
        return image.crop((x,y,x+8,y+8)).tobytes()
    with Image.open(office/'tiles.png') as source, Image.open(dest/'tiles.png') as sheet:
        assert sheet.size==(128,224)
        ids=(0x246,*range(0x2F6,0x2FA),*range(0x306,0x30A),0x319,0x31A,0x31F,0x320)
        for i,tile in enumerate(ids):
            assert pixels(source,tile)==pixels(sheet,first+i),hex(tile)
    new_maps = {'BlackthornMoveHouse':(15,12,1),'BlackthornGymLoft':(19,16,1),
                'DragonsDenShrine':(21,17,1),'LedgerSilverSummit':(32,27,1)}
    extra = {
        'BlackthornCity': (15,32,'MAP_BLACKTHORN_MOVE_HOUSE',8,7,11),
        'BlackthornCity_Gym': (12,4,'MAP_BLACKTHORN_GYM_LOFT',2,16,13),
        'DragonsDen_2F': (20,8,'MAP_DRAGONS_DEN_SHRINE',1,10,14),
        SECOND: (22,8,'MAP_LEDGER_SILVER_SUMMIT',1,15,22),
    }
    for parent,(x,y,target,ordinal,u,v) in extra.items():
        m=all_headers[parent]
        assert m['warp_events'][ordinal:]==[dict(x=x,y=y,elevation=0,dest_map=target,dest_warp_id='0')]
        assert by_code[target]['warp_events']==[dict(x=u,y=v,elevation=0,dest_map=m['id'],dest_warp_id=str(ordinal))]
    for n in (*OWNED,*new_maps):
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
            prior = header['warp_events'][:-1] if n in extra else header['warp_events']
            assert prior==expected['warps'] and header['connections']==edges,n
        else:
            footprints={RIDGE:(32,28,1),FIRST:(30,24,2),SECOND:(26,20,2),**new_maps}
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
        if n in new_maps:
            walkable=dry-active
            assert flood(walkable,min(walkable))==walkable,(n,'Stair used as walk-through')
            for sign in header['bg_events']:
                xy=(sign['x'],sign['y'])
                assert tile(xy)&0xc00 and walkable.intersection(adjacent(*xy)),(n,'Unavailable sign',xy)
            assert all(t&0xc00 or t&0xfc00==0x3000 or t==0x1170 for t in actual),n
            if n=='DragonsDenShrine':
                for y in range(4):
                    for x in range(7):
                        assert tile((7+x,2+y))==0x400|IDS[f'altar_{x}_{y}']
                assert all(tile((x,10))==0x3000|IDS['ford'] for x in (*range(2,8),*range(13,19)))
            elif n=='LedgerSilverSummit':
                assert header['weather']=='WEATHER_SNOW'
                assert all(tile((x,y))&0xc00 for y in range(8) for x in range(w))
                assert all(tile((x,y))&0xc00 for x,y in ((16,8),(17,22),(5,16),(25,16)))
            else:
                assert layout['primary_tileset']=='gTileset_LedgerGoldenrodInterior'
                attrs=words('data/tilesets/primary/ledger_goldenrod/metatile_attributes.bin')
                assert all(attrs[tile(p)&1023]&255==0 for p in walkable)
                assert attrs[tile(next(iter(active)))&1023]&255==(0x65 if n=='BlackthornMoveHouse' else 0x61)
                if n=='BlackthornMoveHouse':
                    for x in (3,11):
                        assert (x,4) in occupied and attrs[tile((x,5))&1023]&255==0x80 and (x,6) in walkable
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
    for left,top in ((8,29),(34,29),(8,18),(34,17),(14,29)):
        for j in range(4):
            for i in range(4):
                cell=actual[(top+j)*48+left+i]
                ref=approved[(top+j)*48+left+i] if left!=14 else approved[(18+j)*48+8+i]
                assert cell&0xc00 and cell&1023==ref&1023,('Incomplete Blackthorn facade',left+i,top+j)
    for y in range(11,18):
        for x in range(21,29):
            expected=approved[y*48+x]
            if 22<=x<=27 and 14<=y<=15:
                expected |= 0x400
            assert actual[y*48+x]==expected,('Unexpected Gym tile, elevation or collision',x,y)
    print('Original eastern layout contracts, regional seams and terrain behavior PASS')

if __name__=='__main__':
    main()
