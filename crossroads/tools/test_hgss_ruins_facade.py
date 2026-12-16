#!/usr/bin/env python3
"""Static comparison for a staged Ruins entrance; does not claim playtesting."""
import json
import io
import struct
import subprocess
from PIL import Image
from pathlib import Path
from stage_hgss_ruins_facade import stage, derive_layout, readwords, FOOTPRINT, DOOR
from stage_hgss_ruins_network import flood


def legacy_facade_input():
    """The stage consumes the kiln-era 40x36 layout and its two original warps."""
    root=Path(__file__).resolve().parents[2]
    rev='b4d14a260b7f1ea721e74a160fbfa127a06a15f5'
    def old(path):
        return subprocess.check_output(['git','show',rev+':'+path],cwd=root)
    original=json.loads(old('data/maps/RuinsOfAlph/map.json'))
    assert original['layout']=='LAYOUT_RUINS_OF_ALPH' and len(original['warp_events'])==2
    tiles=list(struct.unpack('<1440H',old('data/layouts/RuinsOfAlph/map.bin')))
    border=list(struct.unpack('<4H',old('data/layouts/RuinsOfAlph/border.bin')))
    return original,tiles,border


def check():
    root=Path(__file__).resolve().parents[2]
    original,tiles,border=legacy_facade_input()
    layout=next(e for e in json.loads((root/'data/layouts/layouts.json').read_text())['layouts']
                if e['id']=='LAYOUT_RUINS_OF_ALPH')
    changed=derive_layout(layout)
    assert changed['id']!='LAYOUT_RUINS_OF_ALPH' and changed['width']==40 and changed['height']==36
    assert changed['secondary_tileset']=='gTileset_HgssRuinsPublic'
    assert changed['blockdata_filepath']!=layout['blockdata_filepath']
    assert changed['border_filepath']!=layout['border_filepath']
    writes={}
    def write(path, data):
        assert path not in writes
        writes[path]=data
    new, plane, footprint=stage(write,original,tiles,border)
    assert len(writes)==23
    def words(data):return struct.unpack('<%dH'%(len(data)//2),data)
    src=root/'crossroads/donor/hns-ruins-outside/data'
    source_cells=readwords(src/'layouts/RuinsOfAlph_Outside_hns/map.bin')
    primary=src/'tilesets/primary/johto_north_east_hns'
    secondary=src/'tilesets/secondary/ruins_of_alph_outside_hns'
    source_meta=[readwords(primary/'metatiles.bin'),readwords(secondary/'metatiles.bin')]
    source_imgs=[Image.open(primary/'tiles.png'),Image.open(secondary/'tiles.png')]
    output_meta=words(writes['data/tilesets/secondary/hgss_ruins_public/metatiles.bin'])
    output_img=Image.open(io.BytesIO(writes['data/tilesets/secondary/hgss_ruins_public/tiles.png']))
    palette_map={0:7,1:8,5:9}
    for n,(x,y) in enumerate((x,y) for y in range(18,22) for x in range(20,23)):
        i=source_cells[y*46+x]&1023; k=int(i>=640);i-=640*k
        old=source_meta[k][i*8:i*8+8]; rewritten=output_meta[(490+n)*8:(491+n)*8]
        for a,b in zip(old,rewritten):
            assert a&0xc00==b&0xc00 and b>>12==palette_map[a>>12]
            old_tile=a&1023; old_part=int(old_tile>=640);old_tile-=640*old_part
            new_tile=(b&1023)-512
            def crop(im,index):
                return im.crop(((index%16)*8,(index//16)*8,(index%16+1)*8,(index//16+1)*8)).tobytes()
            assert crop(source_imgs[old_part],old_tile)==crop(output_img,new_tile)
    assert new['warp_events'][:2]==original['warp_events']
    assert new['warp_events'][2]==dict(x=DOOR[0],y=DOOR[1],elevation=0,
        dest_map='MAP_RUINS_OF_ALPH_HALL_ENTRANCE',dest_warp_id='0')
    for k in ('object_events','bg_events','coord_events'):
        assert new[k]==original[k],k
    assert new['connections']==[dict(map='MAP_JOHTO_ROUTE36',offset=-8,direction='up')]
    assert new['warp_events'][3:]==[
        dict(x=39,y=y,elevation=0,dest_map='MAP_JOHTO_ROUTE32_ALPH_GATE',dest_warp_id=str(dest))
        for y,dest in ((17,3),(18,1),(19,5))]
    assert all(plane[y*40+39]==0x33f6 for y in (17,18,19))
    assert {(i%40,i//40) for i,v in enumerate(plane) if v!=tiles[i]}==footprint|{(39,y) for y in (17,18,19)}
    assert len(footprint)==FOOTPRINT[2]*FOOTPRINT[3]
    reach=flood(plane,40,36,(DOOR[0],DOOR[1]+1))
    assert DOOR in reach
    assert all((w['x'],w['y']) in reach for w in original['warp_events'])
    assert any((x,0) in reach for x in range(40))
    assert any((39,y) in reach for y in range(36))
    assert any((x,DOOR[1]+1) in reach for x in (DOOR[0]-1,DOOR[0]+1))
    return writes,new,plane,footprint


if __name__=='__main__':
    assert check()==check()
    print('Legacy facade, preserved actors, three Route 32 gate leaves and dry reachability passed static checks.')
