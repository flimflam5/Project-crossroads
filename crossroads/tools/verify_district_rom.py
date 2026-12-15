"""Verify installed map bytes and warp targets. Pass frozen root and output JSON."""
import sys
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

root = Path(sys.argv[1])
rom = (root/'pokeemerald.gba').read_bytes()
digest = hashlib.sha256(rom).hexdigest()
assert (root/'SHA256').read_text().strip() == digest
symbols = {}
for line in subprocess.check_output(['arm-none-eabi-nm','-an',root/'pokeemerald.elf'], text=True).splitlines():
    parts = line.split()
    if len(parts) == 3:
        address, _, name = parts
        symbols[name] = int(address, 16)

def read(address, fmt):
    offset = address - 0x08000000
    assert 0 <= offset <= len(rom)-struct.calcsize(fmt),(address,fmt)
    return struct.unpack_from(fmt, rom, offset)

def bytes_at(address, length):
    offset = address - 0x08000000
    assert 0 <= offset <= len(rom)-length,(address,length)
    return rom[offset:offset+length]

groups = json.loads((root/'data/maps/map_groups.json').read_text())
layouts = {l['id']:(i,l) for i,l in enumerate(json.loads((root/'data/layouts/layouts.json').read_text())['layouts'],1)}
ids = {'MAP_DYNAMIC':(127,127), 'MAP_UNDEFINED':(255,255)}
# Object IDs can assemble even when a build guard omitted their art.
# Check the actual table on this ROM, including the separate story NPCs.
custom = dict(re.findall(r'if \(graphicsId == (OBJ_EVENT_GFX_\w+)\)\s+return &(gObjectEventGraphicsInfo_\w+);',
                         (root/'src/event_object_movement.c').read_text()))
actors = {}
maps = {}
result = []
for group in ('gMapGroup_CrossroadsOlivine', 'gMapGroup_CrossroadsJohtoExpansion', 'gMapGroup_CrossroadsJohtoDistricts'):
    num = groups['group_order'].index(group)
    ptr, = read(symbols['gMapGroups']+num*4, '<I')
    for i,n in enumerate(groups[group]):
        data = json.loads((root/f'data/maps/{n}/map.json').read_text())
        ids[data['id']] = num,i
        header, = read(ptr+i*4,'<I')
        assert header == symbols[n],n
        maps[n] = (num,i,data,header)
for n,(group,index,m,header) in maps.items():
    layout_pointer, events, script, connects = read(header,'<4I')
    assert script == symbols[n+'_MapScripts'],n
    layout_id, = read(header+0x12,'<H')
    expected_ordinal, layout = layouts[m['layout']]
    assert layout_id == expected_ordinal,(n,layout_id,expected_ordinal)
    w,h,border,block,primary,secondary = read(layout_pointer,'<ii4I')
    assert (w,h) == (layout['width'],layout['height']),n
    assert (primary,secondary) == tuple(symbols[layout[t]] for t in ('primary_tileset','secondary_tileset')),n
    for p,key in ((border,'border_filepath'),(block,'blockdata_filepath')):
        expected = (root/layout[key]).read_bytes()
        assert bytes_at(p,len(expected)) == expected,(n,key)
    oc,wc,cc,bc,objects,warps,coords,background = read(events,'<4B4I')
    assert (oc,wc,cc,bc) == tuple(len(m[k]) for k in ('object_events','warp_events','coord_events','bg_events')),n
    for i, actor in enumerate(m['object_events']):
        local, gfx, kind, x, y = read(objects+24*i, '<BHBhh')
        key = actor['graphics_id']
        assert (local, x, y) == (i+1,actor['x'],actor['y']), (n, actor)
        if key.startswith('OBJ_EVENT_GFX_SPECIES('):
            assert gfx & (1 << 14), (n,key,gfx)
            continue
        if key in custom:
            graphic = symbols[custom[key]]
        else:
            assert gfx == symbols[key], (n,key,gfx)
            graphic, = read(symbols['gObjectEventGraphicsInfoPointers']+gfx*4, '<I')
        assert 0x08000000 <= graphic < 0x08000000+len(rom), (n, key, 'Missing compiled object graphics')
        record = actors.setdefault(key,dict(id=gfx,graphic=graphic,locations=[]))
        assert (gfx,graphic) == (record['id'],record['graphic'])
        record['locations'].append([n,x,y])
    for i,e in enumerate(m['warp_events']):
        g,j = ids[e['dest_map']]
        target = e['dest_warp_id']
        if target in ('WARP_ID_DYNAMIC','WARP_ID_NONE','WARP_ID_SECRET_BASE'):
            number = {'WARP_ID_DYNAMIC':127,'WARP_ID_NONE':255,'WARP_ID_SECRET_BASE':126}[target]
        else:
            number = int(target) & 255
        expected = (e['x'],e['y'],e['elevation'],number,j,g)
        assert read(warps+8*i,'<hhBBBB') == expected,(n,i,e)
    c = m['connections'] or []
    if c:
        count,c_link = read(connects,'<iI')
        assert count == len(c),(n,count)
        for i,e in enumerate(c):
            target_group,target_number = ids[e['map']]
            direction={'down':1,'up':2,'left':3,'right':4}[e['direction']]
            expected=direction,e['offset'],target_group,target_number
            assert read(c_link+12*i,'<B3xiBB2x')==expected,(n,e)
    else:
        assert not connects,n
    result.append(dict(map=n,group=group,index=index,width=w,height=h,warp_count=wc,connection_count=len(c),
                       terrain_cells=w*h,object_count=oc,coord_count=cc,bg_count=bc))
report = dict(rom_sha256=digest,source_revision=(root/'REVISION').read_text().strip(),
              maps=len(result),warp_records=sum(r['warp_count'] for r in result),
              connections=sum(r['connection_count'] for r in result),
              terrain_cells=sum(r['terrain_cells'] for r in result),maps_in_rom=result, object_graphics=actors)
Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n')
print(digest,report['maps'],report['warp_records'],report['connections'],report['terrain_cells'])
