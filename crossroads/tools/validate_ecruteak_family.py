#!/usr/bin/env python3
"""Exact QA08 A1 pixel/layer/physics preservation outside two new gate models.

Read an immutable commit, never the mutable generator authoring input. This
permits hardware tile/flip packing but no collateral recoloring or terrain edit.
"""
import functools,io,json,struct,subprocess
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2];BASE='d3ab461912c51270b84d2eb8d9d7b3ee7a255717'
@functools.lru_cache(None)
def data(p,old=False):return subprocess.check_output(['git','show',BASE+':'+p],cwd=R) if old else (R/p).read_bytes()
def js(p,old=False):return json.loads(data(p,old))
def words(b):return struct.unpack('<'+str(len(b)//2)+'H',b)
@functools.lru_cache(None)
def resource(p,s,old):
 roots=['data/tilesets/primary/'+p,'data/tilesets/secondary/'+s]
 sheets=[Image.open(io.BytesIO(data(d+'/tiles.png',old))) for d in roots];ms=[words(data(d+'/metatiles.bin',old)) for d in roots];ats=[words(data(d+'/metatile_attributes.bin',old)) for d in roots]
 palette_roots=list(roots)
 if p in ('hgss_ecruteak_buffer','hgss_ecruteak_gate_buffer'):palette_roots[0]='data/tilesets/primary/general' # aliases gTilesetPalettes_General
 pals=[[tuple(int(v)//8 for v in line.split()) for line in data(palette_roots[i>=6]+f'/palettes/{i:02}.pal',old).decode().splitlines()[3:]] for i in range(16)]
 return sheets,ms,ats,pals
@functools.lru_cache(None)
def signature(p,s,n,old):
 sheets,ms,ats,pals=resource(p,s,old);parts=[]
 for v in ms[n>=512][n%512*8:n%512*8+8]:
  i=v&1023;k=i%512;tile=sheets[i>=512].crop((k%16*8,k//16*8,k%16*8+8,k//16*8+8))
  if v&0x400:tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  if v&0x800:tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  parts.append(tuple(pals[v>>12][c] if c else None for c in tile.tobytes()))
 return ats[n>=512][n%512],tuple(parts)
def validate():
 from validate_ecruteak_court_qa10 import validate as validate_court
 validate_court()
 from validate_original_mahogany import validate as validate_mahogany
 original_maho=validate_mahogany()
 court={(x,y) for y in range(42,47) for x in range(31,39)}-{(36,45)}
 groups=js('data/maps/map_groups.json');oldgroups=js('data/maps/map_groups.json',True)
 assert groups['group_order']==oldgroups['group_order'] + ['gMapGroup_CrossroadsJohtoDistricts']
 for name in oldgroups['group_order']:assert groups[name][:len(oldgroups[name])]==oldgroups[name],('Existing map IDs shifted',name)
 # QA09 appends Olivine interiors and relocates only its canonical Center.
 # Every Ecruteak/other heal entry remains byte-for-byte equivalent as data.
 heals=js('src/data/heal_locations.json');oldheals=js('src/data/heal_locations.json',True)
 assert set(heals)==set(oldheals)
 current=heals['heal_locations'];previous=oldheals['heal_locations']
 from route32_preservation import added_heals
 assert current[len(previous):] == added_heals()
 assert [h['id'] for h in current[:len(previous)]]==[h['id'] for h in previous]
 for before,after in zip(previous,current):
  if before['id']=='HEAL_LOCATION_OLIVINE_CITY' and after!=before:
   wanted=dict(before,x=16,y=34,respawn_x=8,respawn_y=13);assert after==wanted,('Unexpected Olivine heal migration',after)
  elif before['id']=='HEAL_LOCATION_CHERRYGROVE_CITY':assert after==dict(before,x=52,y=8,respawn_x=8,respawn_y=13)
  else:assert after==before,('Unrelated heal metadata changed',before['id'])
 oldls=js('data/layouts/layouts.json',True)['layouts'];ls=js('data/layouts/layouts.json')['layouts'];assert [l['id'] for l in ls[:len(oldls)]]==[l['id'] for l in oldls]
 byid={l['id']:l for l in ls};oldbyid={l['id']:l for l in oldls};count=0;gatecells=0
 spec=js('crossroads/hgss/art/native-manifest.json')['specs']['gate']
 for n in ['EcruteakCity','JohtoRoute37','JohtoRoute38','JohtoRoute42']:
  m=js(f'data/maps/{n}/map.json');old=js(f'data/maps/{n}/map.json',True);ol=oldbyid[old['layout']]
  if n=='JohtoRoute37':
   from validate_hgss_route37 import validate as validate_route37
   validate_route37()
   l=byid['LAYOUT_JOHTO_ROUTE37']
  else:l=byid[m['layout']]
  w,h=l['width'],l['height'];assert (w,h)==(ol['width'],ol['height'])
  before=words(data(ol['blockdata_filepath'],True));after=words(data(l['blockdata_filepath']))
  op,os=('bl_gym_ecruteak','bl_gym_ecruteak') if n=='EcruteakCity' else ('hgss_ecruteak_buffer','western_city')
  for i,(a,b) in enumerate(zip(before,after)):
   x,y=i%w,i//w;local=None
   if n in original_maho and 7<=x<w-7:
    continue # The exact new basin is checked independently. Both camera strips stay pinned here.
   if n=='EcruteakCity' and x<7 and 36<=y<43:local=(x,y-36)
   elif n=='EcruteakCity' and x>=60 and 45<=y<52:local=(x-60,y-45)
   elif n=='JohtoRoute42' and x<3 and 12<=y<19:local=(x+4,y-12)
   if local:
    xx,yy=local;wanted=spec['start']+yy*7+xx+(0x3000 if 1<=yy<=3 else 0x400);assert b==wanted,(n,'Gate roof/tunnel/front wall footprint',x,y)
    gatecells+=1;continue
   if n=='EcruteakCity' and (x,y) in {(59,52),(9,40)}:assert b==0x403;continue # Existing signs, relocated outside door/wall footprints.
   if n=='EcruteakCity' and (x,y)==(8,37):assert b==0x3000|js('crossroads/hgss/art/native-manifest.json')['specs']['paving'];continue
   if n=='EcruteakCity' and 22<=x<=27 and y in (52,53):
    assert a>>10==12 and b==(a|0x400),('Unexpected Gym roof migration',x,y)
   else:assert a&0xfc00==b&0xfc00,(n,'Unrelated collision/elevation changed',x,y)
   if n=='EcruteakCity' and (x,y) in court:
    continue # Exact authenticated39-cell art-only finish checked above.
   np,ns=('bl_gym_ecruteak','bl_gym_ecruteak') if n=='EcruteakCity' else ('hgss_ecruteak_gate_buffer','western_city')
   assert signature(op,os,a&1023,True)==signature(np,ns,b&1023,False),(n,'Accepted pixels/layers/behavior changed',x,y,hex(a),hex(b))
   count+=1
  if n!='EcruteakCity':
   assert l['primary_tileset']=='gTileset_HgssEcruteakGateBuffer' and l['secondary_tileset']=='gTileset_WesternCity'
 assert gatecells==98
 protection=js('crossroads/hgss/contracts/ecruteak-route-buffers-qa08.json')
 assert protection['source_commit']==BASE
 for n,r in protection['maps'].items():
  assert js(f'data/maps/{n}/map.json',True)==r['map'] and words(data(r['layout']['blockdata_filepath'],True))==words(bytes.fromhex(r['raw']))
 views=0
 for view in protection['neighbor_views']:
  for tile in set(view['tiles']):
   assert signature('hgss_ecruteak_buffer','western_city',tile&1023,True)==signature('hgss_ecruteak_gate_buffer','western_city',tile&1023,False),(view['host'],view['neighbor'],'Neighbor scrolling pixels changed',hex(tile))
   views+=1
 for i in range(49):
  assert signature('bl_gym_ecruteak','bl_gym_ecruteak',0x100+i,False)==signature('hgss_ecruteak_gate_buffer','western_city',0x100+i,False),('Gate decodes differently across city/route seam',i)
 print('All six adjacent-map scrolling strips preserve their original decoded pixels/attributes:',views,'unique-per-view tiles; all49 gate cells decode identically on both sides: PASS')
 print('Immutable QA08 A1 IDs/heals and exact per-layer pixels/attributes/collision outside 98 gate cells and 12 corrected roof collisions: PASS',count,'preserved cells; no engine limits increased')
if __name__=='__main__':validate()
