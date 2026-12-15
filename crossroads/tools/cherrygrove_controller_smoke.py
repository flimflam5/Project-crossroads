"""Walk Cherrygrove city, services, all eight entrances and local return travelers."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--save', type=Path, required=True)
p.add_argument('--library', type=Path, required=True)
p.add_argument('--sha256', required=True)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[2]
dest = a.output.resolve()
dest.mkdir(parents=True, exist_ok=False)
private = dest / 'private'
private.mkdir()
battery = private / 'route.sav'
sha = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
assert sha(root / 'pokeemerald.gba') == a.sha256
source_hash = sha(a.save)
shutil.copyfile(a.save, battery)
# Boot the existing native controller driver, stopping before its regional tour.
walker = root / 'crossroads/tools/johto_network_smoke.py'
source = walker.read_text()
boundary = 'plans=json.loads('
assert source.count(boundary) == 1
sys.argv = [walker.name, '--save', str(battery), '--library', str(a.library),
            '--output', str(private / 'controller')]
game = {'__file__': str(walker), '__name__': '__main__'}
exec(compile(source.split(boundary)[0], str(walker), 'exec'), game)
game['dry_only'] = True
lib = game['lib']
frames, key, read = (game[k] for k in ('frames','key','read'))
pos, current, walk = (game[k] for k in ('pos','current','walk'))
syms = game['syms']
records = []
video = None

def capture(name):
    assert lib.emu_image(str(dest / (name + '.png')).encode())

def filmed_frames(n=60,k=0):
    if video is None:
        frames(n,k)
        return
    while n:
        count = min(n,6)
        frames(count,k)
        n -= count
        pixel = video / ('%04d.png' % filmed_frames.index)
        assert lib.emu_image(str(pixel).encode())
        filmed_frames.index += 1

game['frames'] = filmed_frames

def save_continue(room):
    original = pos()
    key(8)
    frames(90)
    for _ in range(12):
        cursor = read('sStartMenuCursorPos',1)
        if read(syms['sCurrentStartMenuActions'] + cursor,1) == 5:
            break
        key(128)
    else:
        raise AssertionError('Save unavailable')
    key(1)
    frames(180)
    for _ in range(8):
        key(1)
        frames(180)
    for _ in range(3):
        key(2)
        frames(120)
    saved = private / (room + '.sav')
    assert lib.emu_save(str(saved).encode(),0)
    assert lib.emu_init(str(root/'pokeemerald.gba').encode())
    assert lib.emu_save(str(saved).encode(),1)
    frames(4500)
    key(8)
    frames(180)
    key(1)
    frames(300)
    assert current() == room and pos() == original
    assert read(syms['gMain']+4) == syms['CB2_Overworld']|1
    game['write']('sWildEncountersDisabled',1,1)
    records.append([room,'save-continue',*original])

city = 'CherrygroveCity'
maps = game['maps']
warp = game['warp']
def cross(destination):
    n=current()
    conn=next(c for c in maps[n]['connections'] if game['ids'][c['map']]==destination)
    game['border'](conn)
    assert current()==destination
    records.append([n,destination,*pos()])

def start_video(name):
    global video
    video=private/name;video.mkdir();filmed_frames.index=0

def finish_video():
    global video
    subprocess.run(['ffmpeg','-v','error','-framerate','10','-i',str(video/'%04d.png'),
                    '-vf','scale=480:320:flags=neighbor','-c:v','libx264','-pix_fmt','yuv420p',
                    '-movflags','+faststart',str(dest/(video.name+'.mp4'))],check=True)
    video=None

def talk(point,direction,filename):
    walk(point)
    # A Surf dismount settles after the grid position has already updated.
    frames(90);frames(1,direction);frames(20);key(1);frames(150)
    assert read('sLockFieldControls',1),(current(),point,'interaction failed')
    capture(filename);game['close']()

def municipal_room(room):
    spots = {
        city + '_Gym': ((5, 6), (6, 7), (2, 3)),
        city + '_Residence': ((5, 2), (9, 3), (4, 7)),
        city + '_Workshop': ((3, 7), (4, 8), (10, 4), (12, 9)),
    }
    start_video(room + '-furniture')
    for x, y in spots[room]:
        count = 0
        for dx, dy, direction in ((0, 1, 64), (-1, 0, 16), (1, 0, 32), (0, -1, 128)):
            approach = (x + dx, y + dy)
            if game['path'](room, approach) is None:
                continue
            walk(approach)
            frames(35, direction)
            frames(12)
            assert current() == room and pos() == approach, (room, 'furniture crossed', (x, y), approach, pos())
            count += 1
        assert count, (room, 'no accessible furniture edge', x, y)
        records.append([room, 'furniture collision', [x, y], count])
    talk((3, 5), 64, room + '-guide')
    talk((11, 3), 64, room + '-notices')
    if room.endswith('_Residence'):
        # Only the HP fixture is set in RAM. Use the attendant's normal
        # prompt and confirm that her existing service heals the same party.
        hp = read('gPlayerPartyPtr') + 86
        maximum = read(hp + 2, 2)
        assert maximum > 1
        game['write'](hp, 1, 2)
        talk((10, 8), 64, room + '-rest-prompt')
        assert read(hp, 2) == maximum, ('Attendant did not restore HP', read(hp, 2), maximum)
        records.append([room, 'rest attendant healed a fixture party member', 1, maximum])
    walk((6, 10))
    finish_video()
    save_continue(room)

assert current() in ('JohtoRoute30', city)
if current() == city:
    cross('JohtoRoute30')
cross(city);capture('Cherrygrove-north-entrance')
cross('JohtoRoute29');cross(city);capture('Cherrygrove-eastern-road')
# Select each opening explicitly so the shortest-path choice cannot hide
# a blocked second or third tile at either boundary.
for outside, exits, outward, inward in (
    ('JohtoRoute30', [((x,0),(x-32,95)) for x in range(35,38)],64,128),
    ('JohtoRoute29', [((63,y),(0,y)) for y in range(14,18)],16,32),
):
    for here, there in exits:
        walk(here); frames(16,outward); frames(100)
        assert (current(), pos()) == (outside,there), (outside,'outward',here,pos())
        frames(16,inward); frames(100)
        assert (current(),pos()) == (city,here), (outside,'inward',there,pos())
        records.append([outside,'individual seam lane both ways',list(here),list(there)])
for index,w in enumerate(maps[city]['warp_events']):
    target=game['ids'][w['dest_map']];x,y=w['x'],w['y'];back=maps[target]['warp_events']
    returns=[i for i,b in enumerate(back) if b['dest_map']==maps[city]['id']]
    assert returns[0]==0
    for return_index in returns:
        walk((x,y+1))
        if return_index==0:capture(target+'-outside')
        if return_index==0 and index in (0,6):start_video(target+'-door')
        warp(index)
        assert current()==target
        assert pos()==(back[0]['x'],back[0]['y']),(target,'enter',pos(),back[0])
        if return_index==0:capture(target+'-inside')
        if video is not None:finish_video()
        if return_index==0 and index==0:
            # Heal through the existing counter and walk down to the escalator.
            talk((8,13),64,'Cherrygrove-Center-nurse')
            warp(2);assert current()==city+'_PokemonCenter_B1F'
            capture('Cherrygrove-Center-basement')
            save_continue(current())
            warp(0);assert current()==target
        if return_index==0 and index==1:
            walk((4,6));frames(1,32);frames(20);key(1);frames(150)
            assert read('sLockFieldControls',1),'No clerk service'
            capture('Cherrygrove-Mart-clerk')
            for _ in range(12):
                key(2);frames(100)
                if not read('sLockFieldControls',1):break
            assert not read('sLockFieldControls',1),'Clerk did not release player'
        if return_index == 0 and index in (2, 3, 4):
            municipal_room(target)
        if return_index==0 and index>=5:
            resident=maps[target]['object_events'][0]
            for dx,dy,direction in ((0,1,64),(-1,0,16),(1,0,32),(0,-1,128)):
                stance=(resident['x']+dx,resident['y']+dy)
                if game['path'](target,stance) is not None:
                    talk(stance,direction,target+'-resident')
                    break
            else:raise AssertionError((target,'unreachable resident'))
        warp(return_index)
        assert current()==city and pos()==(x,y+1),(target,return_index,'exit',current(),pos())
        walk((x,y+2))
        records.append([target,index,return_index,'door round trip and walk away',*pos()])
# A visible jamb must remain solid to a south-to-north approach. Choose the
# east side where each approach cell is clear and outside the sign footprint.
for index in (0,1,2,3,4,5,6,7):
    w=maps[city]['warp_events'][index];x,y=w['x']+1,w['y']
    if game['path'](city,(x,y+1)) is None:continue
    walk((x,y+1));frames(40,64);frames(30)
    assert current()==city and pos()==(x,y+1),('walked through exterior jamb',index,pos())
    records.append(['jamb',index,x,y])
warp(0)
walk((4,17));frames(1,128);frames(20);key(1);frames(180)
for _ in range(8):
    if not read('sLockFieldControls',1):break
    key(1);frames(180)
assert read('sJohtoTestAccess',1)==1,'Center survey desk failed'
warp(0)
walk((27,15))
game['dry_only']=False
start_video('Cherrygrove-surf')
walk((20,17))
assert read('gPlayerAvatar',1)&8
capture('Cherrygrove-Joe-on-Surf')
walk((17,22))
assert not read('gPlayerAvatar',1)&8
finish_video()
talk((17,22),16,'Cherrygrove-island-resident')
walk((12,8));assert not read('gPlayerAvatar',1)&8
walk((13,4));capture('Cherrygrove-lookout')
walk((27,15));assert not read('gPlayerAvatar',1)&8
game['dry_only']=True
records.append(['Cherrygrove','Survey Surf, offshore resident, both coastal steps and return'])
walk((36,9));save_continue(city)
cross('JohtoRoute30');cross(city)
capture('Cherrygrove-return')
assert sha(a.save)==source_hash
report = dict(rom_sha256=a.sha256,source_battery_sha256=source_hash,cases=records,
              transfers=game['warp_trials'],fixtures=['wild encounters disabled in test RAM','Survey Surf toggled at Cherrygrove Center desk','one party member set to 1 HP in RAM to verify the rest attendant'],
              result='PASS')
(dest/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS',records)
