"""Walk both Route 30 house round trips from a real old Route 30 battery."""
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

for index, (room, dx, dy) in enumerate([('JohtoRoute30_ApricornHouse',11,67),
                                        ('JohtoRoute30_MrPokemonHouse',24,6)]):
    assert current() == 'JohtoRoute30'
    walk((dx,dy+1))
    capture(room+'-outside')
    video = private / room
    video.mkdir()
    filmed_frames.index = 0
    game['warp'](index)
    assert current() == room
    ex = game['maps'][room]['warp_events'][0]
    assert pos() == (ex['x'],ex['y']), (room,pos(),ex)
    # Normal steps toward the table, then a held direction into both blocked
    # table cells. A successful bump never moves Joe through either surface.
    for x in (6,7):
        y = 7 if index == 0 else 8
        walk((x,y))
        game['frames'](32,64)
        game['frames'](20)
        assert pos() == (x,y)
        records.append([room,'table-bump',x,y-1])
    capture(room+'-inside')
    npc = game['maps'][room]['object_events'][0]
    stance = (npc['x'],npc['y']+1)
    walk(stance)
    game['frames'](1,64)
    game['frames'](20)
    key(1)
    game['frames'](140)
    assert read('sLockFieldControls',1)
    capture(room+'-resident')
    game['close']()
    video = None
    save_continue(room)
    game['warp'](0)
    assert current() == 'JohtoRoute30' and pos() == (dx,dy+1),(room,pos())
    walk((dx,dy+2))
    records.append([room,'round-trip and walk away',dx,dy+2])
    subprocess.run(['ffmpeg','-v','error','-framerate','10','-i',str(private/room/'%04d.png'),
                    '-vf','scale=480:320:flags=neighbor','-c:v','libx264','-pix_fmt','yuv420p',
                    '-movflags','+faststart',str(dest/(room+'.mp4'))],check=True)
assert sha(a.save) == source_hash
report = dict(rom_sha256=a.sha256, source_battery_sha256=source_hash, cases=records,
              transfers=game['warp_trials'], fixtures=['wild encounters disabled in test RAM'],
              result='PASS')
(dest/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS', records)
