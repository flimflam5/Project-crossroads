#!/usr/bin/env python3
"""Normal old-save Continue then actual controller tours. No map/warp RAM writes."""
import argparse,ctypes as C,hashlib,json,struct,subprocess,shutil
from pathlib import Path
from collections import deque
R=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--save',type=Path,required=True);p.add_argument('--library',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cluster');p.add_argument('--targets',help='Comma-separated map names for focused checks; empty selects none');p.add_argument('--all-edges',action='store_true');p.add_argument('--resume',type=Path);args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
lib=C.CDLL(str(args.library.resolve()))
for fn,types in [('emu_init',[C.c_char_p]),('emu_frames',[C.c_int,C.c_int]),('emu_read',[C.c_uint,C.c_int]),('emu_write',[C.c_uint,C.c_uint,C.c_int]),('emu_save',[C.c_char_p,C.c_int]),('emu_state',[C.c_char_p,C.c_int]),('emu_image',[C.c_char_p])]:getattr(lib,fn).argtypes=types
lib.emu_read.restype=C.c_uint
syms={}
for line in subprocess.check_output(['arm-none-eabi-nm','-an',str(R/'pokeemerald.elf')],text=True).splitlines():
 a=line.split()
 if len(a)==3:
  try:syms[a[2]]=int(a[0],16)
  except ValueError:pass
assert lib.emu_init(str(R/'pokeemerald.gba').encode())
def read(a,w=4):return lib.emu_read(syms.get(a,a),w)
def write(a,v,w=4):lib.emu_write(syms.get(a,a),v,w)
def frames(n=60,k=0):lib.emu_frames(k,n)
def key(k):frames(1,k);frames(20)
def sb():return read('gSaveBlock1Ptr')
def pos():return read(sb(),2),read(sb()+2,2)
groups=json.loads((R/'data/maps/map_groups.json').read_text());base=groups['gMapGroup_CrossroadsOlivine'];west=groups.get('gMapGroup_CrossroadsJohtoExpansion',[]);names=base+west;locations={n:(75,i) for i,n in enumerate(base)}|{n:(76,i) for i,n in enumerate(west)};bylocation={v:k for k,v in locations.items()};maps={n:json.loads((R/f'data/maps/{n}/map.json').read_text()) for n in names};ids={m['id']:n for n,m in maps.items()};layouts={l['id']:l for l in json.loads((R/'data/layouts/layouts.json').read_text())['layouts']}
size={n:(layouts[m['layout']]['width'],layouts[m['layout']]['height']) for n,m in maps.items()};raw={n:struct.unpack('<'+str(size[n][0]*size[n][1])+'H',(R/layouts[m['layout']]['blockdata_filepath']).read_bytes()) for n,m in maps.items()}
def current():
 loc=(read(sb()+4,1),read(sb()+5,1));assert loc in bylocation,('Left Johto',loc)
 return bylocation[loc]
def close():
 for _ in range(18):
  if not read('sLockFieldControls',1):return
  key(1);frames(90)
 assert not read('sLockFieldControls',1)
if args.resume:
 assert args.resume.with_suffix('.sha256').read_text().strip()==hashlib.sha256((R/'pokeemerald.gba').read_bytes()).hexdigest()
 assert lib.emu_state(str(args.resume).encode(),1)
else:
 assert lib.emu_save(str(args.save.resolve()).encode(),1)
 frames(4500);assert read(syms['gMain']+4)==syms['CB2_BlackLedgerTitle']|1
 key(8);frames(180);key(1);frames(300);assert read(syms['gMain']+4)==syms['CB2_Overworld']|1
 print('Normal old battery-save Continue:',current(),pos(),'PASS',flush=True)
import sys
def failed(kind,error,trace):
 lib.emu_state(str(args.output/'failure.snapshot').encode(),0)
 (args.output/'failure.sha256').write_text(hashlib.sha256((R/'pokeemerald.gba').read_bytes()).hexdigest())
 lib.emu_image(str(args.output/'failure.png').encode())
 sys.__excepthook__(kind,error,trace)
sys.excepthook=failed
start=args.output/'start.snapshot';assert lib.emu_state(str(start).encode(),0);start.with_suffix('.sha256').write_text(hashlib.sha256((R/'pokeemerald.gba').read_bytes()).hexdigest())
# Disable random encounters only in the test process, never the ROM.
write('sWildEncountersDisabled',1,1)
choice=read(sb()+0x1590,2);partycount=read(read('gPlayerPartyCountPtr'),1)
# Resolve real native behaviors, including directional Bell Tower ramps.
import re
from johto_movement import next_position
from hgss_gate_arrivals import arrivals,gate_connections
arrival_only=arrivals();gate_borders=gate_connections();warp_trials=[];dry_only=False
# These are actual scripted traversal actions, not debugger teleports. The
# dynamic elevator destination is read from the engine immediately before exit.
LIFT='OlivineCity_Lighthouse_Elevator'
LIFT_FLOORS={'OlivineCity_Lighthouse_1F':(2,2,3),'OlivineCity_Lighthouse_6F':(5,2,1)}
WINDOW='OlivineCity_Lighthouse_4F'
BALCONY='OlivineCity_Lighthouse_Balcony'
window_enabled=BALCONY in maps and any(e.get('script')=='Hgss_OlivineWindowDrop' for e in maps.get(WINDOW,{}).get('coord_events',[]))
def dynamic_destination():
 a=sb()+0x14;loc=read(a,1),read(a+1,1);assert loc in bylocation,('Dynamic warp leaves Johto',loc)
 return bylocation[loc],read(a+2,1)

headers=(R/'src/data/tilesets/headers.h').read_text();met=(R/'src/data/tilesets/metatiles.h').read_text();attrfiles=dict(re.findall(r'const u16 (gMetatileAttributes_\w+)\[\] = INCBIN_U16\("([^" ]+)"\)',met));attrs={}
for tileset_key,body in re.findall(r'const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}',headers,re.S):
 m=re.search(r'\.metatileAttributes\s*=\s*(\w+)',body)
 if m and m[1] in attrfiles:
  data=(R/attrfiles[m[1]]).read_bytes();attrs[tileset_key]=struct.unpack('<'+str(len(data)//2)+'H',data)
def behavior(n,x,y):
 w,h=size[n]
 if not(0<=x<w and 0<=y<h):return None
 tile=raw[n][y*w+x]&1023;l=layouts[maps[n]['layout']];return attrs[l['primary_tileset'] if tile<512 else l['secondary_tileset']][tile%512]&255
fall_cells={r['name']:{tuple(p) for p in r.get('fall_tiles',[])} for r in json.loads((R/'crossroads/hgss/service-review.json').read_text())}
if window_enabled:fall_cells.setdefault(WINDOW,set()).add((16,9))
def safe(n,p):
 x,y=p;w,h=size[n]
 return p not in fall_cells.get(n,set()) and 0<=x<w and 0<=y<h and (not dry_only or raw[n][y*w+x]>>12==3) and raw[n][y*w+x]&0xc00==0 and raw[n][y*w+x]>>12 in (1,3) and (raw[n][y*w+x]&1023)!=0x38d and not any((o['x'],o['y'])==p for o in maps[n]['object_events'])
def local_path(n,start,target):
 blocked={(e['x'],e['y']) for i,e in enumerate(maps[n]['warp_events']) if (n,i) not in arrival_only} - {start,target};q=deque([start]);prev={start:None}
 while q:
  x,y=q.popleft()
  if (x,y)==target:break
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   v=next_position(x,y,dx,dy,lambda a,b:behavior(n,a,b))
   if v is not None and v not in prev and v not in blocked and safe(n,v):prev[v]=(x,y);q.append(v)
 if target not in prev:return None
 route=[];v=target
 while prev[v] is not None:route.append(v);v=prev[v]
 return list(reversed(route))
def path(n,target):return local_path(n,pos(),target)
def active_warps(n):return {(e['x'],e['y']) for i,e in enumerate(maps[n]['warp_events']) if (n,i) not in arrival_only}
def walk(target):
 global water_entries
 n=current();route=path(n,target);assert route is not None,(n,pos(),'No foot path',target)
 for to in route:
  old=pos();k=16 if to[0]>old[0] else 32 if to[0]<old[0] else 128 if to[1]>old[1] else 64
  water=raw[n][to[1]*size[n][0]+to[0]]>>12==1
  surfing=read('gPlayerAvatar',1)&8
  if water and not surfing:
   # Dry ground cannot advance into water. Hold long enough to finish the
   # previous walk step and face the shoreline before pressing A.
   frames(16,k);frames(30);key(1);frames(180)
   for _ in range(4):key(1);frames(180)
   frames(400);close()
   assert read('gPlayerAvatar',1)&8,('Survey Surf failed',n,old,to)
   water_entries+=1
   print('Actual session-only Surf entry:',n,old,'to',pos(),'PASS',flush=True)
  else:
   frames(1 if abs(to[0]-old[0])+abs(to[1]-old[1])==2 else 8 if surfing else 16,k);frames(60 if abs(to[0]-old[0])+abs(to[1]-old[1])==2 else 20)
   if pos()==old:frames(8 if surfing else 16,k);frames(20)
  assert current()==n and pos()==to,(n,old,to,current(),pos())
def warp(index):
 n=current();index=arrival_only.get((n,index),index);e=maps[n]['warp_events'][index];x,y=e['x'],e['y'];w,h=size[n]
 expected=dynamic_destination()[0] if e['dest_map']=='MAP_DYNAMIC' else ids[e['dest_map']]
 approaches=[((x,y+1),64),((x-1,y),16),((x+1,y),32),((x,y-1),128)]
 if y==h-1 or behavior(n,x,y)==0x65:approaches=[((x,y-1),128)]+approaches[:-1]
 for target,k in approaches:
  if (target==pos() or target not in active_warps(n)) and path(n,target) is not None:walk(target);break
 else:raise AssertionError((n,'No warp approach',e,pos()))
 for _ in range(3):
  frames(16,k);frames(180)
  if current()!=n or (expected==n and pos() not in [(x,y),target]):break
 assert current()==expected,('Wrong warp',n,index,current(),pos(),expected)
 if expected==n:
  back=maps[n]['warp_events'][int(e['dest_warp_id'])];expected_xy=(back['x'],back['y'])
  # Native ladder/Aqua Hideout pads have no automatic exit step. Both Bell7F
  # same-map pads use0x67, so a plain walk past a failed trigger cannot pass.
  if behavior(n,*expected_xy) in [0x61,0x67]:assert pos()==expected_xy,('Same-map pad failed to relocate',n,index,pos(),expected_xy)
 warp_trials.append(dict(source=n,source_warp=index,threshold=[x,y],expected_map=expected,actual_map=current(),arrival=list(pos()),result='PASS'))
 return n,current()
def lift(floor,index=0):
 assert current()==LIFT and floor in LIFT_FLOORS
 x,y,target=LIFT_FLOORS[floor];walk((x,y+1));frames(1,64);frames(20);key(1);frames(180);close()
 actual=dynamic_destination();assert actual==(floor,target),('Panel did not set native dynamic warp',floor,actual)
 a,b=warp(index);assert b==floor;return a,b
def window_fall():
 assert window_enabled and current()==WINDOW
 walk((15,9));frames(16,16);frames(240)
 assert current()==BALCONY and pos()==(14,9),('Window drop did not reach balcony',current(),pos())
 return WINDOW,BALCONY

def border(c):
 n=current();dst=ids[c['map']];w,h=size[n];dw,dh=size[dst];d=c['direction'];candidates=[]
 if (n,dst) in gate_borders:go(dst);return n,current() # Actual gate-room journey, not an inert seam crossing.
 for t in range(w if d in ['up','down'] else h):
  old=(t,0) if d=='up' else (t,h-1) if d=='down' else (0,t) if d=='left' else (w-1,t)
  new=(t-c['offset'],dh-1) if d=='up' else (t-c['offset'],0) if d=='down' else (dw-1,t-c['offset']) if d=='left' else (0,t-c['offset'])
  if old in {(e['x'],e['y']) for e in maps[n]['warp_events']}:continue
  route=path(n,old)
  if route is not None and safe(dst,new):candidates.append((len(route),old,new))
 if not candidates and any(e['script'].startswith('Hgss_') and 'GateEnter' in e['script'] for e in maps[n]['coord_events']):
  go(dst);return n,current()
 assert candidates,(n,pos(),'No crossing',c)
 _,old,new=min(candidates);walk(old);k={'up':64,'down':128,'left':32,'right':16}[d];frames(16,k);frames(180)
 assert current()==dst,('Wrong border',n,c,current(),pos())
 return n,current()
visited=set();transitions=[];tested_edges=set();water_entries=0
route_cache={}
def ports(n,start):
 key=(n,start)
 if key in route_cache:return route_cache[key]
 result=[];w,h=size[n]
 for i,e in enumerate(maps[n]['warp_events']):
  if (n,i) in arrival_only or e['dest_map']=='MAP_DYNAMIC':continue
  x,y=e['x'],e['y'];approaches=[(x,y+1),(x-1,y),(x+1,y),(x,y-1)]
  if any((p==start or p not in active_warps(n)) and safe(n,p) and local_path(n,start,p) is not None for p in approaches):
   other=ids[e['dest_map']];back=maps[other]['warp_events'][int(e['dest_warp_id'])]
   result.append((('warp',i),(other,(back['x'],back['y']))))
 for c in maps[n]['connections'] or []:
  other=ids[c['map']];dw,dh=size[other];d=c['direction']
  if (n,other) in gate_borders:continue
  for t in range(w if d in ['up','down'] else h):
   old=(t,0) if d=='up' else (t,h-1) if d=='down' else (0,t) if d=='left' else (w-1,t)
   new=(t-c['offset'],dh-1) if d=='up' else (t-c['offset'],0) if d=='down' else (dw-1,t-c['offset']) if d=='left' else (0,t-c['offset'])
   if old not in {(e['x'],e['y']) for e in maps[n]['warp_events']} and safe(other,new) and local_path(n,start,old) is not None:
    result.append((('border',c),(other,new)));break
 if n==LIFT:
  for floor,(_,_,index) in LIFT_FLOORS.items():
   if floor in maps and local_path(n,start,(LIFT_FLOORS[floor][0],LIFT_FLOORS[floor][1]+1)) is not None:
    dest=maps[floor]['warp_events'][index];result.append((('lift',floor),(floor,(dest['x'],dest['y']))))
 if window_enabled and n==WINDOW and local_path(n,start,(15,9)) is not None:result.append((('window',None),(BALCONY,(14,9))))
 route_cache[key]=result;return result
def go(dst,target_warp=None):
 # Canonical Bell floors have disjoint walkway components and same-map pads.
 # Plan by entry position rather than assuming every exit on a map is reachable.
 for _ in range(160):
  initial=(current(),pos());q=deque([initial]);prev={initial:None};edges={};goal=None
  while q:
   state=q.popleft();n,start=state;out=ports(n,start)
   if n==dst and (target_warp is None or any(e==('warp',target_warp) if isinstance(target_warp,int) else e[0]==target_warp for e,_ in out)):goal=state;break
   for edge,to in out:
    if to not in prev:prev[to]=state;edges[to]=edge;q.append(to)
  assert goal is not None,('No traversable map route',initial,dst,target_warp)
  if goal==initial:return
  v=goal
  while prev[v]!=initial:v=prev[v]
  kind,e=edges[v];a,b=border(e) if kind=='border' else lift(e) if kind=='lift' else window_fall() if kind=='window' else warp(e);transitions.append([a,b,kind]);visited.add(b)
 raise AssertionError(('Too many transitions',dst))

plans=json.loads((R/'crossroads/johto/manifest.json').read_text())['planned'];targets=[p['name'] for p in plans if p['name'] in names and (not args.cluster or p['cluster']==args.cluster)]
if args.targets is not None:
 targets=[n for n in args.targets.split(',') if n];assert all(n in names for n in targets)
# The desk toggles access. A same-ROM resumed snapshot can already contain
# the RAM-only session flag, so interacting again would disable it. Cold boot
# still must enable access through the real UI, never a debugger flag write.
access_before=read('sJohtoTestAccess',1);assert access_before in [0,1]
if access_before==0:
 go('OlivineCity_HarborOffice');walk((1,6))
 flags=bytes(read(sb()+0x1270+i,1) for i in range(300))
 frames(1,64);frames(20);key(1);frames(180)
 for _ in range(8):
  if not read('sLockFieldControls',1):break
  key(1);frames(180)
 assert bytes(read(sb()+0x1270+i,1) for i in range(300))==flags
 print('Actual survey desk enables RAM-only water access without changing saved flags: PASS',flush=True)
else:
 assert args.resume is not None,'Cold Continue must not inherit session-only Survey access'
 print('Exact-ROM resumed snapshot retains already-enabled Survey session; no second toggle: PASS',flush=True)
assert read('sJohtoTestAccess',1)==1
for n in targets:
 go(n);visited.add(n)
 if maps[n]['map_type'] in ['MAP_TYPE_CITY','MAP_TYPE_ROUTE'] and safe(n,(size[n][0]//2,size[n][1]//2)):
  walk((size[n][0]//2,size[n][1]//2))
 if n=='EcruteakCity_BellTower_Roof':walk((15,17))
 assert lib.emu_image(str(args.output/f'{n}.png').encode())
 if n in ['IcePath_3F','BlackthornCity','CianwoodCity','JohtoRoute41','NewBarkLab','NewBarkTown','GoldenrodCity_PokemonCenter_1F']:
  snap=args.output/(n+'.snapshot');lib.emu_state(str(snap).encode(),0);snap.with_suffix('.sha256').write_text(hashlib.sha256((R/'pokeemerald.gba').read_bytes()).hexdigest())
 if 'PokemonCenter_1F' in n:
  nurse=next(o for o in maps[n]['object_events'] if 'NURSE' in o.get('local_id',''));walk((nurse['x'],nurse['y']+2));write(read('gPlayerPartyPtr')+86,1,2);frames(1,64);frames(20);key(1);frames(180)
  for _ in range(8):key(1);frames(180)
  for _ in range(5):key(2);frames(60)
  assert read(read('gPlayerPartyPtr')+86,2)==read(read('gPlayerPartyPtr')+88,2)>0
  assert (read(sb()+0x1c,1),read(sb()+0x1d,1))==locations[n.rsplit('_PokemonCenter_1F',1)[0]]
  print('Nurse healing/local respawn:',n,'PASS',flush=True)
 if args.all_edges:
  for index,e in enumerate(maps[n]['warp_events']):
   if (n,index) in arrival_only or e['dest_map']=='MAP_DYNAMIC':continue
   other=ids[e['dest_map']];back=int(e['dest_warp_id']);ident=tuple(sorted([(n,index),(other,back)]))
   if ident in tested_edges:continue
   go(n,index);a,b=warp(index);transitions.append([a,b,'warp']);a,b=warp(back);transitions.append([a,b,'warp'])
   assert current()==n;tested_edges.add(ident)
  for c in maps[n]['connections'] or []:
   other=ids[c['map']];ident=tuple(sorted([(n,-1),(other,-1)]))
   if ident in tested_edges:continue
   go(n);a,b=border(c);transitions.append([a,b,'border']);reverse=next(b for b in maps[other]['connections'] if ids[b['map']]==n);a,b=border(reverse);transitions.append([a,b,'border'])
   assert current()==n;tested_edges.add(ident)
 assert read(sb()+0x1590,2)==choice and read(read('gPlayerPartyCountPtr'),1)==partycount
 print('Controller visit:',n,pos(),'PASS',flush=True)
go('OlivineCity')
end=args.output/'finished.snapshot';lib.emu_state(str(end).encode(),0);end.with_suffix('.sha256').write_text(hashlib.sha256((R/'pokeemerald.gba').read_bytes()).hexdigest())
(args.output/'coverage.json').write_text(json.dumps(dict(visited=sorted(visited),targets=targets,transitions=transitions,tested_roundtrip_edges=len(tested_edges),tested_edges=sorted(tested_edges),warp_trials=warp_trials,actual_surf_entries=water_entries),indent=2)+'\n')
print('Actual controller visits/return, healing and retained starter/party: PASS',len(targets),'target maps',len(transitions),'transitions',flush=True)
