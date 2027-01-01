#!/usr/bin/env python3
"""Independent owner asset, legacy pixel/save-contract and two-door validation."""
import hashlib,json,struct,copy
from pathlib import Path
from PIL import Image
from build_eight_gym_integration import BASE,B,A,CODES,SOURCES,normalize_map,overlay,interior_overlay,symbol,source_contract,source_bytes
R=Path(__file__).resolve().parents[2]

# Each original city is an append-only, independently authored layout. The
# old layout and private Gym allocation still carry their previous contracts.
ORIGINAL_CITY_LAYOUTS = {
    'AzaleaTown': ('LAYOUT_LEDGER_AZALEA_TOWN', 'LedgerAzaleaTown', None),
    'GoldenrodCity': ('LAYOUT_LEDGER_GOLDENROD_DISTRICT', 'LedgerGoldenrodCity', 'gTileset_LedgerGoldenrodDistrict'),
    'CianwoodCity': ('LAYOUT_BLACK_LEDGER_COAST_CIANWOOD_CITY', 'BlackLedgerCoastCianwoodCity', None),
    'MahoganyTown': ('LAYOUT_BL_MAHOGANY_TOWN', 'BlackLedgerMahoganyTown', None),
    'BlackthornCity': ('LAYOUT_LEDGER_BLACKTHORN_GARDENS', 'LedgerBlackthornGardens', None),
}
ORIGINAL_CITY_WARPS = {
    'AzaleaTown': ((11,19,'MAP_ILEX_FOREST_EAST_GATE','2'),),
    'CianwoodCity': ((17,8,'MAP_CIANWOOD_CITY_CAMERA_HOUSE','0'),
                     (33,30,'MAP_CIANWOOD_CITY_HARBOR_HOUSE','0')),
    'BlackthornCity': ((15,32,'MAP_BLACKTHORN_MOVE_HOUSE','0'),),
    'GoldenrodCity': (
        (35,8,'MAP_GOLDENROD_RAIL_STATION','0'),(36,8,'MAP_GOLDENROD_RAIL_STATION','1'),
        (33,18,'MAP_GOLDENROD_BICYCLE_SHOP','0'),(46,18,'MAP_GOLDENROD_FLOWER_SHOP','0'),
        (21,16,'MAP_GOLDENROD_NAME_RATER','0'),(9,17,'MAP_GOLDENROD_FRIENDSHIP_HOUSE','0'),
        (21,35,'MAP_GOLDENROD_BILLS_HOUSE','0'),(50,36,'MAP_GOLDENROD_GAME_CORNER','0'),
        (51,36,'MAP_GOLDENROD_GAME_CORNER','1'),(38,36,'MAP_GOLDENROD_RECORDS_OFFICE','0'),
        (46,25,'MAP_GOLDENROD_DEPARTMENT_STORE','1'),
        (20,42,'MAP_GOLDENROD_GLOBAL_TERMINAL','0'),(21,42,'MAP_GOLDENROD_GLOBAL_TERMINAL','1'),
        (22,8,'MAP_JOHTO_ROUTE35_CITY_GATE','0'),(23,8,'MAP_JOHTO_ROUTE35_CITY_GATE','1'),
    ),
    'MahoganyTown': ((40,28,'MAP_MAHOGANY_TOWN_SUPPLY_OFFICE','0'),
                     (29,10,'MAP_JOHTO_ROUTE43_MAHOGANY_GATE','0'),
                     (30,10,'MAP_JOHTO_ROUTE43_MAHOGANY_GATE','1')),
}
ORIGINAL_CITY_SIGNS = {
    'CianwoodCity': ((16,10,'Tidelands_CameraSign'),(32,32,'Tidelands_HarborSign')),
    'GoldenrodCity': ((18,43,'Canal_TerminalSign'), (20,9,'BLPark_CitySign')),
    'BlackthornCity': ((14,33,'Summit_MoveSign'),),
    'AzaleaTown': ((6,19,'BLForest_AzaleaGarden'),(38,31,'BLForest_AzaleaWellPost')),
    'MahoganyTown': ((38,29,'BlSupplyOffice_Sign'),(28,11,'BlUnder_TownPost')),
}

def original_city_events(city, normal, canonical):
    """Project only documented original city additions onto the older header."""
    added = ORIGINAL_CITY_WARPS.get(city, ())
    if added:
        expected = [dict(x=x,y=y,elevation=0,dest_map=dest,dest_warp_id=warp)
                    for x,y,dest,warp in added]
        assert normal['warp_events'][-len(expected):] == expected,(city,'Wrong appended travel')
        del normal['warp_events'][-len(expected):]
    signs = ORIGINAL_CITY_SIGNS.get(city, ())
    if signs:
        expected = [dict(type='sign',x=x,y=y,elevation=0,player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=label)
                    for x,y,label in signs]
        assert normal['bg_events'][-len(expected):] == expected,(city,'Wrong appended signs')
        del normal['bg_events'][-len(expected):]
    if city == 'CianwoodCity':
        sailor = [e for e in normal['object_events'] if e.get('script')=='LedgerAqua_CianwoodSailor']
        assert len(sailor)==1 and (sailor[0]['x'],sailor[0]['y'])==(40,22)
        normal['object_events']=[e for e in normal['object_events'] if e.get('script')!='LedgerAqua_CianwoodSailor']
    if city == 'GoldenrodCity':
        old = canonical['object_events'][3]
        assert (old['x'],old['y'])==(23,34)
        assert normal['object_events'][3]==dict(old,x=24,y=36)
        normal['object_events'][3]=old
    if city == 'BlackthornCity':
        expected = dict(canonical['bg_events'][0],script='Ledger_BlackthornCity_Directions')
        assert normal['bg_events'][0] == expected
        normal['bg_events'][0] = canonical['bg_events'][0]
    normal['layout'] = canonical['layout']
    return normal

def validate():
 def load(p):return json.loads((R/p).read_text())
 plans=load('crossroads/art/eight_gyms_v1/integration.json')['cities'];ls={l['id']:l for l in load('data/layouts/layouts.json')['layouts']};meta_cache={};count=0
 for name,sha in load('crossroads/art/eight_gyms_v1/SHA256SUMS.json').items():assert hashlib.sha256((A/name).read_bytes()).hexdigest()==sha,('Owner archive altered',name)
 def resources(primary,secondary):
  paths=[R/'data/tilesets'/k/d for k,d in [primary,secondary]];ms=[];at=[];pals=[]
  for p in paths:
   b=(p/'metatiles.bin').read_bytes();ms.append(struct.unpack('<'+str(len(b)//2)+'H',b));b=(p/'metatile_attributes.bin').read_bytes();at.append(struct.unpack('<'+str(len(b)//2)+'H',b))
  for i in range(16):pals.append([tuple(int(v)//8 for v in line.split()) for line in (paths[0 if i<6 else 1]/f'palettes/{i:02}.pal').read_text().splitlines()[3:]])
  return [Image.open(p/'tiles.png') for p in paths],ms,at,pals
 def signature(res,id):
  sheets,ms,at,pals=res;out=[]
  for v in ms[id>=512][id%512*8:id%512*8+8]:
   num=v&1023;k=num%512;im=sheets[num>=512].crop((k%16*8,k//16*8,k%16*8+8,k//16*8+8))
   if v&0x400:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   if v&0x800:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   out.append(tuple(pals[v>>12][i] if i else None for i in im.tobytes()))
  return at[id>=512][id%512],tuple(out)
 for n,p in plans.items():
  c=source_contract(n);m=load(f'data/maps/{n}/map.json');l=ls[m['layout']];w,h=l['width'],l['height']
  original = ORIGINAL_CITY_LAYOUTS.get(n)
  active_original = original is not None and l['id'] == original[0]
  coast = active_original and n == 'CianwoodCity'
  normal=normalize_map(n,m)
  if active_original:normal=original_city_events(n,normal,c['map'])
  assert normal==c['map'],(n,'Unrelated city events changed')
  legacy_layout=dict(c['layout'],primary_tileset=symbol(n,True),secondary_tileset=symbol(n))
  assert ls[legacy_layout['id']]==legacy_layout,(n,'Historic layout metadata changed')
  wanted=legacy_layout
  if active_original:
   _,folder,secondary=original
   wanted=dict(legacy_layout,id=l['id'],name=folder+'_Layout',
               blockdata_filepath=f'data/layouts/{folder}/map.bin',
               border_filepath=f'data/layouts/{folder}/border.bin',
               secondary_tileset=secondary or symbol(n))
  assert l==wanted,(n,'Unexpected live layout shape or tileset')
  old=source_bytes(n,c)
  archived=(R/legacy_layout['blockdata_filepath']).read_bytes()
  assert archived==overlay(n,old,w,h),(n,'Historic Gym exterior layout changed')
  active=(R/l['blockdata_filepath']).read_bytes()
  before=struct.unpack('<'+str(w*h)+'H',old)
  after=struct.unpack('<'+str(w*h)+'H',archived)
  live=struct.unpack('<'+str(w*h)+'H',active)
  oldres=resources(*[(SOURCES[c['layout'][k]][0],SOURCES[c['layout'][k]][1]) for k in ['primary_tileset','secondary_tileset']])
  newres=resources(('primary','bl_gym_'+p['code']),('secondary','bl_gym_'+p['code']))
  live_resources=newres
  if active_original and n=='GoldenrodCity':
   live_resources=resources(('primary','bl_gym_goldenrod'),('secondary','ledger_goldenrod'))
  # Stamp positions marked None are intentional transparent surroundings.
  # Check every other foreground cell on the active map, including its
  # pixels, priority, elevation, collision, palette and metatile behavior.
  x,y=p['origin']
  for i,expected in enumerate(p['stamp']):
   if expected is None:continue
   live_cell=live[(y+i//8)*w+x+i%8]
   row,col=divmod(i,8)
   body = row in (3,4) and 1<=col<=6
   body |= n in ('AzaleaTown','VioletCity') and row==2 and 2<=col<=5
   body |= n in ('OlivineCity','MahoganyTown','GoldenrodCity','CianwoodCity') and row==4
   body |= n=='GoldenrodCity' and row==3
   assert live_cell==(expected | (0x400 if body else 0)),(n,'Owner facade cell or roof mask changed',i)
   assert signature(live_resources,live_cell&1023)==signature(newres,expected&1023),(n,'Live owner facade graphics changed',i)
  allowed=set()
  for x,y,ww,hh in [p['old_footprint'],[*p['origin'],8,7]]:allowed|={(X,Y) for Y in range(y,y+hh) for X in range(x,x+ww)}
  if n=='AzaleaTown':
   # The separately attributed donor kiln sits in the legacy city
   # layout. Verify its source pixels and attributes before excluding its
   # sixteen tiles from the unchanged-baseline comparison below.
   from hns_kiln_facade import D
   kp=p['kiln'];assert kp['origin']==[19,30] and kp['door']==[20,33]
   paths=[D/'tilesets/primary/johto_south_hns',D/'tilesets/secondary/azalea_town_hns'];sm=[];sa=[];sheets=[]
   for q in paths:
    z=(q/'metatiles.bin').read_bytes();sm.append(struct.unpack('<'+str(len(z)//2)+'H',z))
    z=(q/'metatile_attributes.bin').read_bytes();sa.append(struct.unpack('<'+str(len(z)//2)+'H',z));sheets.append(Image.open(q/'tiles.png'))
   dm=(D/'layouts/AzaleaTown_hns/map.bin').read_bytes();dm=struct.unpack('<'+str(len(dm)//2)+'H',dm)
   donor_pal={i:[tuple(int(v)//8 for v in line.split()) for line in (paths[int(i>=6)]/f'palettes/{i:02}.pal').read_text().splitlines()[3:]] for i in [0,2,7,10,11]}
   for i,dest in enumerate(kp['metatile_ids']):
    x,y=i%4,i//4;source=dm[(20+y)*62+37+x];ident=source&1023;k=int(ident>=640);j=ident-(640 if k else 0)
    raw=after[(30+y)*w+19+x];assert raw==kp['stamp'][i] and live[(30+y)*w+19+x]==raw and raw&1023==dest
    expected_attr=sa[k][j];expected_collision=source&0xc00
    if i==13:expected_attr=(expected_attr&~255)|0x60;expected_collision=0
    assert newres[2][1][dest-512]==expected_attr and raw&0xc00==expected_collision
    words=sm[k][j*8:j*8+8];target=newres[1][1][(dest-512)*8:(dest-511)*8]
    for sv,dv in zip(words,target):
     sid=sv&1023;dk=dv&1023
     if sid==0:assert dk==0;continue
     sk=int(sid>=640);sid-=640 if sk else 0;di=dk%512
     src=sheets[sk].crop((sid%16*8,sid//16*8,sid%16*8+8,sid//16*8+8)).tobytes()
     dst=newres[0][dk>=512].crop((di%16*8,di//16*8,di%16*8+8,di//16*8+8)).tobytes()
     assert src==dst and sv&0xc00==dv&0xc00
     assert donor_pal[sv>>12]==newres[3][dv>>12]
    allowed.add((19+x,30+y))
   door=m['warp_events'][7];assert (door['x'],door['y'],door['dest_map'],door['dest_warp_id'])==(20,33,'MAP_AZALEA_TOWN_CHARCOAL_KILN','0')
   kiln=load('data/maps/AzaleaTown_CharcoalKiln/map.json');assert kiln['warp_events'][0]['dest_map']==m['id'] and kiln['warp_events'][0]['dest_warp_id']=='7'
   anim=(R/'graphics/door_anims/hns_johto_general.png').read_bytes()
   assert anim==(D.parent/'graphics/door_anims/johtogeneral_hns.png').read_bytes()
   assert Image.open(R/'graphics/door_anims/hns_johto_general.png').size==(16,48)
   header=(R/'include/constants/azalea_kiln_door.h').read_text()
   assert f"METATILE_AZALEA_KILN_DOOR {kp['metatile_ids'][13]}" in header
   assert f"AZALEA_KILN_DOOR_PALETTE {kp['palette_mapping']['2']}" in header
   assert f"AZALEA_KILN_ORIGIN_X {kp['origin'][0]}" in header
   assert f"AZALEA_KILN_ORIGIN_Y {kp['origin'][1]}" in header
   assert 'AZALEA_KILN_WIDTH 4' in header and 'AZALEA_KILN_HEIGHT 4' in header
   source=(R/'src/field_door.c').read_text()
   entry=source.split('.metatileNum = METATILE_AZALEA_KILN_DOOR,',1)[1].split('},',1)[0]
   assert '.tileset = &gTileset_BlGymAzaleaSecondary' in entry and '.size = DOOR_SIZE_1x1' in entry and '.tiles = sDoorAnimTiles_AzaleaKiln' in entry
   # A preexisting save can stand on any old walkable tile of the new facade.
   # Prove at least a conservative non-warp escape from each; runtime Continue
   # tests are still required because this graph does not model object behavior.
   from collections import deque
   for yy in range(30,34):
    for xx in range(19,23):
     was=before[yy*w+xx]
     if was&0xc00 or was>>12!=3:continue
     queue=deque([(xx,yy)]);seen={(xx,yy)};escaped=False
     while queue:
      X,Y=queue.popleft()
      if not (19<=X<23 and 30<=Y<34):escaped=True;break
      for nx,ny in [(X-1,Y),(X+1,Y),(X,Y-1),(X,Y+1)]:
       if not (0<=nx<w and 0<=ny<h) or (nx,ny) in seen or (nx,ny)==(20,33):continue
       value=after[ny*w+nx]
       if value&0xc00 or value>>12!=3:continue
       seen.add((nx,ny));queue.append((nx,ny))
     assert escaped,('Old Azalea save cannot escape kiln footprint',xx,yy)
  used=set()
  for i,(a,b) in enumerate(zip(before,after)):
   if (i%w,i//w) in allowed:continue
   assert a==b,(n,'Outside historic Gym footprint changed',i%w,i//w)
   used.add(a&1023)
  for id in used:assert signature(oldres,id)==signature(newres,id),(n,'Legacy pixels/palette/attributes changed',hex(id))
  assert max((v&1023 for words in newres[1] for v in words),default=0)<1024
  for i,point in zip(p['exterior_warps'],p['doors']):
   e=m['warp_events'][i];assert [e['x'],e['y']]==point;inside=load('data/maps/'+p['interior']+'/map.json');back=inside['warp_events'][int(e['dest_warp_id'])];assert back['dest_map']==m['id'] and int(back['dest_warp_id'])==i
   raw=live[point[1]*w+point[0]];assert raw&0xc00==0 and live_resources[2][raw&1023>=512][(raw&1023)%512]&255==0x60
  normalized_inside=normalize_map(p['interior'],inside)
  from johto_gym_training_rooms import STAIRS
  if inside['name'] in STAIRS:
   sx,sy,upper_id=STAIRS[inside['name']]
   assert normalized_inside['warp_events'].pop()==dict(x=sx,y=sy,elevation=0,dest_map=upper_id,dest_warp_id='0')
   assert len(inside['warp_events'])==3
  if coast:
   normalized_inside['layout']=c['interior']['layout']
   assert normalized_inside['bg_events'][0]['script']=='Coast_CianwoodCity_Gym_Notice0'
   normalized_inside['bg_events'][0]['script']=c['interior']['bg_events'][0]['script']
   from validate_black_ledger_coast import validate as validate_coast
   validate_coast()
  assert normalized_inside==c['interior'],(n,'Unrelated Gym events changed')
  il=ls[inside['layout']];before_inside=(R/f'crossroads/hgss/authoring/{inside["name"]}.bin').read_bytes() if 'raw_path' in c else (B/(inside['name']+'.bin')).read_bytes()
  if not coast:
   actual_inside=(R/il['blockdata_filepath']).read_bytes()
   assert actual_inside==interior_overlay(inside['name'],before_inside,il['width'],il['height']),(n,'Unrelated interior terrain changed')
   from johto_gym_training_rooms import ROOMS, verify_training_floor
   if inside['name'] in ROOMS:
    verify_training_floor(inside['name'],before_inside,actual_inside,inside)

  asset=Image.open(A/'assets'/p['code']/'building.png');_,ms,at,pals=newres
  for cell,id in enumerate(p['metatile_ids']):
   x,y=cell%8,cell//8;words=ms[1][(id-512)*8:(id-511)*8]
   assert at[1][id-512]>>12==(1 if y>=5 else 0)
   for j,v in enumerate(words[4:]):
    tile=v&1023;k=tile%512;actual=newres[0][tile>=512].crop((k%16*8,k//16*8,k%16*8+8,k//16*8+8))
    if v&0x400:actual=actual.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if v&0x800:actual=actual.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    expected=asset.crop((x*16+j%2*8,y*16+j//2*8,x*16+j%2*8+8,y*16+j//2*8+8)).tobytes();assert actual.tobytes()==expected,(n,'Owner Gym pixels changed',cell,j)
  count+=len(used)
 print('Eight owner Gym assets, preserved historic layouts and exact active facade stamps: PASS',count,'historic metatiles. All Gym leaves and the Azalea kiln retain their native door behavior.')
 return set(plans)
if __name__=='__main__':validate()
