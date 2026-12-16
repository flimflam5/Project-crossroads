"""Exercise both ends of the Azalea and Ilex lodge, including old-save recovery."""
import argparse
import hashlib
import json
import shutil
import sys
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('sha')
parser.add_argument('battery', type=Path)
parser.add_argument('out', type=Path)
parser.add_argument('--library', default='/tmp/johto-bridge.so')
parser.add_argument('--before',action='store_true')
options = parser.parse_args()
root = options.root.resolve()
out = options.out.resolve()
out.mkdir(parents=True, exist_ok=False)
private = out / 'private'
private.mkdir()
rom = root / 'pokeemerald.gba'
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(rom) == options.sha
previous_battery = digest(options.battery)
test_battery = private / 'older-input.sav'
shutil.copyfile(options.battery, test_battery)

walker = root / 'crossroads/tools/johto_network_smoke.py'
sys.path.insert(0, str(walker.parent))
sys.argv = [walker.name, '--save', str(test_battery), '--output', str(private/'runtime'),
            '--library', options.library]
source = walker.read_text()
marker = 'plans=json.loads('
assert source.count(marker) == 1
game = {'__name__': '__main__', '__file__': str(walker)}
exec(compile(source.split(marker)[0], str(walker), 'exec'), game)
game['dry_only'] = True
read, key, frames, lib, walk, go, warp, border, pos, current, syms, sb = [
    game[k] for k in ('read','key','frames','lib','walk','go','warp','border','pos','current','syms','sb')
]

def capture(label):
    name = f'{label}.png'
    assert lib.emu_image(str(out/name).encode())
    return name

def check_no_floor_arrow():
    player = read(syms['gPlayerAvatar']+5,1)
    assert player < 16
    obj = syms['gObjectEvents']+player*0x24
    sprite = read(obj+0x1B,1)
    assert sprite < 64
    for _ in range(30):
        frames(1)
        flags = read(syms['gSprites']+sprite*0x44+0x3E,1)
        assert flags&4, (current(),pos(),'warp arrow on ordinary floor')

def payload():
    def data(address, length):
        return bytes(read(address+i,1) for i in range(length))
    encryption_key = read(read('gSaveBlock2Ptr') + 0xAC)
    party_count = read(read('gPlayerPartyCountPtr'),1)
    return {
        'starter': read(sb()+0x1590,2),
        'party': hashlib.sha256(data(read('gPlayerPartyPtr'),party_count*100)).hexdigest(),
        'boxes': hashlib.sha256(data(read('gPokemonStoragePtr'),0x83D0)).hexdigest(),
        'flags': hashlib.sha256(data(sb()+0x1270,300)).hexdigest(),
        'money': read(sb()+0x490) ^ encryption_key,
        'coins': read(sb()+0x494,2) ^ (encryption_key&65535),
        'inventory': [
            (read(sb()+0x560+i*4,2), read(sb()+0x562+i*4,2) ^ (encryption_key&65535))
            for i in range(186)
        ],
    }

def save_and_continue(label, exit_step):
    loc, coords = current(), pos()
    check_no_floor_arrow()
    old_payload = payload()
    key(8)
    frames(90)
    for _ in range(12):
        cursor = read('sStartMenuCursorPos',1)
        if read(syms['sCurrentStartMenuActions']+cursor,1) == 5:
            break
        key(128)
    else:
        raise AssertionError('Save action missing')
    key(1)
    for _ in range(8):
        frames(180)
        key(1)
    for _ in range(3):
        frames(120)
        key(2)
    assert read(syms['gMain']+4) == syms['CB2_Overworld']|1
    battery = private / f'{label}.sav'
    assert lib.emu_save(str(battery).encode(),0)
    assert lib.emu_init(str(rom).encode()) and lib.emu_save(str(battery).encode(),1)
    frames(4500)
    assert read(syms['gMain']+4) == syms['CB2_BlackLedgerTitle']|1
    key(8)
    frames(180)
    key(1)
    frames(300)
    assert read(syms['gMain']+4) == syms['CB2_Overworld']|1
    assert (current(),pos()) == (loc,coords) and payload() == old_payload
    check_no_floor_arrow()
    image = capture(f'{label}-cold-continue')
    game['write']('sWildEncountersDisabled',1,1)
    walk(exit_step)
    assert (current(),pos()) == (loc,exit_step)
    image2 = capture(f'{label}-walk-away')
    return dict(map=loc, position=coords, walkaway=exit_step, images=[image,image2],
                party_boxes_flags_bag_money_exact=True, no_spurious_arrow_before_and_after_continue=True)

assert current() == 'AzaleaTown'
if options.before:
    walk((11,20))
    capture('old-garden')
    walk((11,18))
    save_and_continue('future-lodge',(11,19))
    assert digest(options.battery)==previous_battery
    print('Old fixture stood at (11,18), saved and continued.')
    raise SystemExit

data = dict(rom=options.sha, start=pos(), controls=[], random_encounters_suppressed=True)
assert pos() != (11,18) and game['safe'](current(),pos()) and pos() not in game['active_warps'](current())
capture('recovered')
print('Earlier save recovered at',pos(),flush=True)
def record(label):
    data['controls'].append(dict(name=label, map=current(), at=pos(),
        facing=read(syms['gObjectEvents'] + read(syms['gPlayerAvatar']+5,1)*36+24,1) & 15,
        image=capture(label)))
    print(label,current(),pos(),flush=True)

def inspect(p,label,k=64):
    walk(p)
    frames(1,k)
    frames(22)
    key(1)
    frames(240)
    assert read('sLockFieldControls',1),(p,label)
    record(label)
    game['close']()
    assert pos()==p

def blocked(p,k):
    walk(p)
    frames(36,k)
    frames(24)
    assert pos()==p,(current(),p,pos())
    check_no_floor_arrow()
    data.setdefault('blocked',[]).append([current(),p,k])

def trip(ordinal,expected,label):
    warp(ordinal)
    assert current()==expected
    record(label)

gate='IlexForest_EastGate'
town='AzaleaTown'
woods='IlexForest'
for p,k in (((10,20),64),((12,20),64),((9,18),16),((13,18),32),((11,16),128)):
    blocked(p,k)
inspect((22,10),'apricorn-plaque')
trip(4,'AzaleaTown_Workshop','workshop')
inspect((3,5),'workshop-guide')
inspect((11,3),'workshop-notes')
trip(0,town,'workshop-return')
walk((11,20))
frames(1,64)
frames(24)
record('garden')
cells=private/'frames'
cells.mkdir()
step=0
def shoot(total,k=0):
    global step
    for _ in range(total):
        frames(4,k)
        assert lib.emu_image(str(cells/f'{step:04}.png').encode())
        step+=1
shoot(9)
shoot(4,64)
shoot(47)
assert current()==gate,(current(),pos())
record('town-entry')
shoot(4,64)
shoot(9)
shoot(4,64)
shoot(9)
assert current()==gate and pos()[1]<11
subprocess.run(['ffmpeg','-loglevel','error','-threads','1','-framerate','15','-i',str(cells/'%04d.png'),
    '-vf','scale=480:320:flags=neighbor','-pix_fmt','yuv420p','-threads','1',str(out/'lodge-entry.mp4')],check=True)
inspect((13,8),'town-board')
inspect((2,8),'forest-board')
inspect((7,6),'warden')
inspect((9,9),'forester')
walk((6,7))
data['continue']=save_and_continue('lodge',(5,7))
for leaf in (0,1):
    walk((3+leaf,10))
    trip(leaf,woods,f'forest-{leaf}')
    assert pos()==(28,24)
    walk((28,25))
    if leaf==0:
        blocked((27,24),64)
        blocked((29,24),64)
    trip(1,gate,f'forest-reentry-{leaf}')
    walk((4,8))
for leaf in (2,3):
    walk((9+leaf,10))
    trip(leaf,town,f'azalea-{leaf}')
    assert pos()==(11,20)
    walk((11,21))
    trip(8,gate,f'town-reentry-{leaf}')
    walk((12,8))
trip(0,woods,'forest-departure')
walk((28,25))
for dest in (town,woods,town):
    border(next(c for c in game['maps'][current()]['connections'] if game['ids'][c['map']]==dest))
    assert current()==dest
    walk((3,22) if dest==town else (36,24))
    record('direct-road-'+str(len(data['controls'])))
assert digest(options.battery)==previous_battery and digest(rom)==options.sha
data.update(warps=game['warp_trials'],source_save_unchanged=True)
(out/'results.json').write_text(json.dumps(data,indent=2)+'\n')
