#!/usr/bin/env python3
"""Actual controller tours of the original eastern mountain maps."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
p.add_argument('--save',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--sha256',required=True)
p.add_argument('--tour',choices=('mountain','ice','town','silver'),required=True)
p.add_argument('--record',action='store_true')
a=p.parse_args()
r=a.root.resolve()
out=a.output.resolve()
out.mkdir(parents=True,exist_ok=True)
source_hash=hashlib.sha256(a.save.read_bytes()).hexdigest()
assert hashlib.sha256((r/'pokeemerald.gba').read_bytes()).hexdigest()==a.sha256
battery=out/'trial-copy.sav'
assert battery!=a.save.resolve()
shutil.copyfile(a.save,battery)

driver=r/'crossroads/tools/johto_network_smoke.py'
text=driver.read_text()
assert text.count('plans=json.loads(')==1
sys.argv=[str(driver),'--save',str(battery),'--library','/tmp/johto-bridge.so','--output',str(out/'driver')]
sys.path.insert(0,str(driver.parent))
d={'__file__':str(driver),'__name__':'__main__'}
exec(compile(text.split('plans=json.loads(')[0],str(driver),'exec'),d)
d['dry_only']=True
current,pos=map(d.get,('current','pos'))
frames,read,key,lib=map(d.get,('frames','read','key','lib'))
walk,warp,go=map(d.get,('walk','warp','go'))
maps,size,behavior=map(d.get,('maps','size','behavior'))
original_safe=d['safe']
# Use normal safe ground for route finding. Separate scenarios deliberately
# exercise automatic sliding and downward cliff jumps via actual key input.
def route_ground(name, point):
    return original_safe(name, point) and behavior(name,*point)!=0x20
d['safe']=route_ground
report=dict(rom_sha256=a.sha256,legacy_save_sha256=source_hash,tour=a.tour,
            setup='Old native ROM battery, normal cold Continue, actual controller. Random encounters suppressed only in test RAM.',
            cases=[])

def check():
    assert hashlib.sha256(a.save.read_bytes()).hexdigest()==source_hash
    report['transfers']=d['warp_trials']
    (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')

def note(label,**details):
    frames(60)
    filename=out/(label+'.png')
    assert lib.emu_image(bytes(filename))
    with Image.open(filename) as image:
        colors=len(image.getcolors(65_536))
        assert colors>8,(label,'Missing room art')
    report['cases'].append(dict(case=label,map=current(),position=pos(),colors=colors,**details))
    print(label,current(),pos(),flush=True)
    check()

def services(target):
    if target=='BlackthornCity_PokemonCenter_1F':
        walk((7,4))
        party=read('gPlayerPartyPtr')
        d['write'](party+86,1,2)
        frames(1,64)
        frames(20)
        key(1)
        frames(180)
        assert read('sLockFieldControls',1),'Nurse did not begin service'
        for _ in range(8):
            if not read('sLockFieldControls',1):
                break
            key(1)
            frames(180)
        assert read(party+86,2)==read(party+88,2)>1
        assert not read('sLockFieldControls',1)
        note('blackthorn-nurse-heals',fixture='Copied party HP lowered to one in emulator RAM')
    if target=='BlackthornCity_Mart':
        walk((3,3))
        frames(1,32)
        frames(20)
        key(1)
        frames(150)
        assert read('sLockFieldControls',1),'Clerk did not begin service'
        note('blackthorn-mart-clerk')
        for _ in range(12):
            key(2)
            frames(100)
            if not read('sLockFieldControls',1):
                break
        assert not read('sLockFieldControls',1)

def room(number,target,return_warp,tag):
    origin=current()
    assert warp(number)[1]==target
    note(tag+'-arrive')
    services(target)
    assert warp(return_warp)[1]==origin
    move_clear()
    note(tag+'-return')

def move_clear():
    x,y=pos()
    exits=d['active_warps'](current())
    dest=next(p for p in ((x,y+1),(x-1,y),(x+1,y),(x,y-1))
              if p not in exits and d['path'](current(),p)==[p])
    walk(dest)

def shared_road(label):
    # The sand texture repeats across the whole east road. Check both banks
    # on the frame actually presented, outside the banner and Joe's sprite.
    with Image.open(out/(label+'.png')) as shot:
        road=shot.convert('RGB')
        samples=[road.crop((x,72,x+16,88)) for x in range(0,240,16) if x!=112]
        counts=sorted(n for n,_ in samples[0].getcolors())
        assert counts==[3,6,8,34,205], (label,'Invalid east road texture',counts)
        assert all(block.tobytes()==samples[0].tobytes() for block in samples), (label,'Torn road')

def border_to(target,expected=3):
    start=current()
    to_id=maps[target]['id']
    edge=next(c for c in maps[start]['connections'] if c['map']==to_id)
    dct=edge['direction'];offset=edge['offset']
    horizontal=dct in ('left','right')
    width,height=size[start]
    tw,th=size[target]
    axis_count=height if horizontal else width
    opposite={'left':'right','right':'left','up':'down','down':'up'}[dct]
    k={'left':32,'right':16,'up':64,'down':128}
    for t in range(axis_count):
        sb= {'left':(0,t),'right':(width-1,t),'up':(t,0),'down':(t,height-1)}[dct]
        z=t-offset
        dest={'left':(tw-1,z),'right':(0,z),'up':(z,th-1),'down':(z,0)}[dct]
        if not d['safe'](start,sb) or not d['safe'](target,dest):
            continue
        walk(sb)
        for _ in range(3):
            frames(16,k[dct]);frames(100)
            if current()==target:break
        assert current()==target and pos()==dest,(start,target,dct,t,current(),pos(),dest)
        label=start+'-to-'+target+'-'+str(t)
        note(label)
        if start=='JohtoRoute44' and target=='MahoganyTown':
            shared_road(label)
        for _ in range(3):
            frames(16,k[opposite]);frames(100)
            if current()==start:break
        assert current()==start and pos()==sb,(target,start,dct,t,current(),pos(),sb)
        if start=='JohtoRoute44' and target=='MahoganyTown':
            note(label+'-return')
            shared_road(label+'-return')
        expected-=1
    assert expected==0,(start,target,expected)
    # Start the next leg from the far map via ordinary movement again.
    d['border'](edge)
    assert current()==target

def slide():
    name=current();w,h=size[name]
    buttons=((1,0,16),(-1,0,32),(0,-1,64),(0,1,128))
    for y in range(2,h-2):
        for x in range(2,w-2):
            if not d['safe'](name,(x,y)) or (x,y) in d['active_warps'](name):
                continue
            for dx,dy,k in buttons:
                i=1
                while behavior(name,x+i*dx,y+i*dy)==0x20:
                    i+=1
                end=(x+i*dx,y+i*dy)
                if i<=2 or not d['safe'](name,end) or d['path'](name,(x,y)) is None:
                    continue
                walk((x,y))
                clip = out/f'frames-{name}'
                index = 0

                def filmed_frames(count, keys=0):
                    nonlocal index
                    if not a.record:
                        frames(count,keys)
                        return
                    clip.mkdir(exist_ok=True)
                    for base in range(0,count,3):
                        frames(min(3,count-base),keys)
                        assert lib.emu_image(bytes(clip/f'{index:04d}.png'))
                        index+=1

                filmed_frames(1,k)
                filmed_frames(70)
                if pos()==(x,y):
                    filmed_frames(16,k)
                    filmed_frames(100)
                if a.record:
                    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','20','-i',str(clip/'%04d.png'),
                                    '-vf','scale=480:320:flags=neighbor','-pix_fmt','yuv420p',
                                    '-movflags','+faststart',str(out/(name+'-slide.mp4'))],check=True)
                assert current()==name and pos()==end,(name,(x,y),end,pos())
                note(name+'-ice-slide',start=[x,y],expected=list(end))
                return
    raise AssertionError((name,'Missing tested ice lane'))

def ledge():
    name='JohtoRoute45';assert current()==name
    walk((18,22))
    frames(1,128);frames(70)
    if pos()==(18,22):
        frames(16,128);frames(100)
    assert pos()==(18,24), (name,'south jump',pos())
    frames(16,64);frames(100)
    assert pos()==(18,24), (name,'reverse ledge collision',pos())
    note('route45-one-way-ledge-and-reverse-bump',start=[18,22])

assert current()=='BlackthornCity'
note('legacy-continue')
if a.tour=='town':
    for i,target,back in ((0,'BlackthornCity_PokemonCenter_1F',0),
                          (1,'BlackthornCity_Mart',0),
                          (2,'BlackthornCity_Gym',0),
                          (7,'BlackthornCity_Gym',1),
                          (3,'BlackthornCity_Residence',0),
                          (4,'BlackthornCity_Workshop',0)):
        room(i,target,back,target+'-'+str(i))
    assert warp(6)[1]=='DragonsDen_1F'
    note('den-upper-pools')
    room(0,'DragonsDen_2F',0,'den-watch-alcove')
    assert warp(1)[1]=='BlackthornCity'
    move_clear()
    note('den-return-and-walk-away')
elif a.tour=='ice':
    assert warp(5)[1]=='IcePath_4F'
    for floor in (4,3,2,1):
        assert current()==f'IcePath_{floor}F'
        slide()
        if floor>1:assert warp(0)[1]==f'IcePath_{floor-1}F'
    assert warp(1)[1]=='JohtoRoute44'
    border_to('MahoganyTown')
    d['border'](next(c for c in maps['MahoganyTown']['connections'] if c['map']==maps['JohtoRoute44']['id']))
    assert warp(0)[1]=='IcePath_1F'
    for floor in (1,2,3):
        assert warp(0 if floor==1 else 1)[1]==f'IcePath_{floor+1}F'
        note('ice-eastward-'+str(floor+1))
    assert warp(1)[1]=='BlackthornCity'
    move_clear()
    note('ice-return-and-walk-away')
elif a.tour=='silver':
    border_to('JohtoRoute45')
    border_to('LedgerSilverRidge')
    note('silver-ridge-approach')
    assert warp(0)[1]=='LedgerSilverCave_1F'
    note('silver-lower-pools')
    room(1,'LedgerSilverCave_2F',0,'silver-upper-outlook')
    assert warp(0)[1]=='LedgerSilverRidge'
    move_clear()
    note('silver-ridge-return')
    d['border'](maps['LedgerSilverRidge']['connections'][0])
    note('silver-route45-return')
else:
    border_to('JohtoRoute45')
    ledge()
    room(0,'DarkCave_3F',1,'mountain-cave')
    border_to('JohtoRoute46')
    for i in (1,2):
        room(i,'JohtoRoute29_Route46Gate',1,'route46-gate-'+str(i))
    assert warp(0)[1]=='DarkCave_2F'
    room(0,'DarkCave_1F',0,'west-cave-gallery')
    room(1,'DarkCave_3F',0,'ridge-cave-gallery')
    assert warp(0)[1]=='DarkCave_1F' and warp(1)[1]=='JohtoRoute31'
    move_clear()
    note('route31-cave-return-and-walk-away')
    assert warp(0)[1]=='DarkCave_1F' and warp(0)[1]=='DarkCave_2F' and warp(2)[1]=='JohtoRoute46'
    move_clear()
    note('route46-cave-return-and-walk-away')
report['result']='PASS'
check()
