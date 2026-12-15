"""Controller-only service and gate tests from copies of earlier in-game saves."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(options, tmp):
    root = options.root.resolve()
    out = options.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rom = root / 'pokeemerald.gba'
    assert digest(rom) == options.sha256
    original = digest(options.save)
    trial = tmp/'private.sav'
    shutil.copyfile(options.save,trial)
    shared = root/'crossroads/tools/johto_network_smoke.py'
    sys.path.insert(0,str(shared.parent))
    game = {'__file__':str(shared)}
    sys.argv = [str(shared),'--save',str(trial),'--library',str(options.library.resolve()),'--output',str(tmp)]
    prefix, marker, _ = shared.read_text().partition('plans=json.loads(')
    assert marker
    exec(compile(prefix,str(shared),'exec'),game)
    game['dry_only'] = True
    lib, syms, read, frames, key, pos, current, walk, warp, go, close = (
        game[k] for k in 'lib syms read frames key pos current walk warp go close'.split())
    rows = []

    def capture(name):
        assert lib.emu_image(str(out/f'{name}.png').encode())
        facing = read(syms['gObjectEvents'] + read(syms['gPlayerAvatar']+5,1)*36+24,1) & 15
        rows.append(dict(name=name,map=current(),position=pos(),facing=facing))
        print(rows[-1],flush=True)

    def task(label):
        return any(read(syms['gTasks']+40*i+4,1) and read(syms['gTasks']+40*i) == syms[label]|1 for i in range(16))

    def press(spot, direction=64):
        walk(spot)
        frames(16,direction)
        frames(24)
        assert pos() == spot
        key(1)
        frames(140)
        assert read('sLockFieldControls',1) or read(syms['gMain']+4)!=syms['CB2_Overworld']|1

    def notice(spot,name):
        press(spot)
        capture(name)
        close()

    if options.tour == 'violet':
        assert current() == 'VioletCity'
        for i, approach in ((13,(62,54)), (12,(62,54)), (11,(63,52))):
            walk(approach)
            capture(f'{i}-approach')
            warp(i)
            assert current() == 'VioletCity_EastGate' and pos() == (1,7)
            capture(f'{i}-gate')
            walk((4,7))
            warp(0)
            assert current() == 'VioletCity' and pos() == (62,54)
            capture(f'{i}-exit')
            walk((59,55))
            capture(f'{i}-clear')
    elif options.tour == 'canal':
        assert current() == 'GoldenrodCity'
        # Try the north edge of the central wall and both side returns.
        for p,k in [((23,36),64),((15,41),16),((26,41),32),((20,38),128)]:
            walk(p)
            frames(32,k)
            frames(30)
            assert pos() == p
            capture('blocked-%d-%d'%p)
        notice((18,44),'terminal-sign')
        for i in (0,1):
            walk((19+3*i,43))
            walk((20+i,43))
            warp(21+i)
            assert current()=='GoldenrodGlobalTerminal'
            walk((9+i,12))
            capture(f'entry-{i}')
            warp(i)
            assert current()=='GoldenrodCity' and pos()==(20+i,42)
            walk((20+i,44))
            capture(f'return-{i}')
        warp(21)
        notice((9,7),'reception')
        press((3,6))
        for _ in range(4):
            if task('Task_HandleMultichoiceInput'):
                break
            key(1)
            frames(90)
        assert task('Task_HandleMultichoiceInput')
        capture('pc-menu')
        for _ in range(6):
            key(2)
            frames(60)
            if not read('sLockFieldControls',1):
                break
        assert not read('sLockFieldControls',1)
        press((16,6))
        assert read(syms['gMain']+4)==syms['CB2_Atlas']|1
        capture('route-atlas')
        key(2)
        frames(180)
        close()
        warp(2)
        for x in (4,5,9,10,14,15):
            notice((x,8),f'gallery-{x}')
        warp(1)
        press((8,6))
        assert task('Task_HandleYesNoInput')
        capture('send-signal')
        key(1)
        frames(220)
        assert all(read(syms['gStringVar4']+i,1)==read(syms['Canal_Reply']+i,1) for i in range(12))
        capture('signal-received')
        close()
        warp(0)
        warp(0)
        warp(1)
    else:
        go('GoldenrodRadioControl')
        press((10,7))
        frames(240)
        assert not read('sLockFieldControls',1)
        capture('station-chime')
        warp(1)
        notice((11,8),'antenna')
        warp(0)
        go('GoldenrodSortingTunnel')
        notice((14,5),'sorting-line')
        warp(1)
        notice((12,12),'freight')
        warp(1)
        assert current()=='GoldenrodDepartmentStore_B1F'
        capture('delivery')
        warp(len(game['maps'][current()]['warp_events'])-1)
        assert current()=='GoldenrodFreightWarehouse'
        warp(0)
        warp(0)
        assert current()=='GoldenrodUnderground'
        capture('return')
    assert digest(options.save)==original and digest(rom)==options.sha256
    (out/'results.json').write_text(json.dumps(dict(sha256=options.sha256,source_save_unchanged=True,
        controls=rows,warps=game['warp_trials'],random_encounters_suppressed=True),indent=2)+'\n')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','save','library','output'):
        parser.add_argument('--'+arg,type=Path,required=True)
    parser.add_argument('--sha256',required=True)
    parser.add_argument('--tour',choices=('violet','canal','radio'),required=True)
    with TemporaryDirectory() as tmp:
        run(parser.parse_args(),Path(tmp))
