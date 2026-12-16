"""Native walk, replay, interaction, save and old-battery drills at National Park."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

from build_johto_athletics import CITY, PARK_ROAD, PARK, CITY_GATE, PARK_GATE, GROUNDS, DOME, GALLERY, TRACK, OWNED
from validate_johto_athletics import LINKS
from player_sprite_visibility import visible_pixels

UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16
STEPS = ((0,-1,UP),(0,1,DOWN),(-1,0,LEFT),(1,0,RIGHT))
VIEWS = {CITY:(23,10), CITY_GATE:(6,6), PARK_ROAD:(11,8), PARK_GATE:(8,6),
         GROUNDS:(15,12), DOME:(11,8), TRACK:(5,7), GALLERY:(9,7), PARK:(11,31)}
BLOCKS = {
    CITY: ((21,8), (24,8), (20,9)),
    CITY_GATE: ((3,9), (8,8)),
    PARK_ROAD: ((9,27), (11,27), (10,6), (12,6), (1,9), (4,9)),
    PARK: ((10,29), (12,29), (10,30)),
    PARK_GATE: ((3,8), (13,8), (5,8)),
    GROUNDS: ((3,16), (28,13), (13,12), (21,18), (23,18),
              (10,8), (10,11), (14,11), (17,11), (21,11), (21,8), (14,6), (17,6)),
    DOME: ((3,9), (6,11), (15,9), (16,9), (8,2)),
    TRACK: ((4,5), (19,5), (4,13), (19,13), (12,7)),
    GALLERY: ((4,5), (10,5), (15,5), (4,9)),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument('--save', type=Path, required=True)
    old = p.add_mutually_exclusive_group()
    old.add_argument('--before', action='store_true', help='Make old gate footprint batteries on ca4f6cef')
    old.add_argument('--legacy', type=Path, help='Read a private output directory from --before')
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--rom-sha256', required=True)
    p.add_argument('--revision', required=True)
    p.add_argument('--quick', action='store_true')
    a = p.parse_args()
    root, out = a.root.resolve(), a.output.resolve()
    sys.path.insert(0, str(root/'crossroads/tools'))
    from qa10_city_runtime import load
    out.mkdir(parents=True, exist_ok=False)
    old_save = digest(a.save)
    copy = out/'copied-input.sav'
    shutil.copyfile(a.save, copy)
    h = load(copy, a.library, out, a.rom_sha256, a.revision, local_start=True)
    if a.before:
        assert a.rom_sha256 == 'ca4f6cefc4d978edaa390794f1332d08d556d52b8c529d7cf39521ab903dc006'
        proof = []
        for name,point,shot,label in (
            (CITY,(22,7),(23,10),'city-plaza'),
            (PARK_ROAD,(10,26),(10,29),'south-lodge'),
            (PARK_ROAD,(11,5),(11,8),'pond-lodge'),
            (PARK,(11,28),(11,31),'park-lodge'),
        ):
            h['go'](name)
            h['walk'](shot)
            h['shot'](label+'-before')
            h['walk'](point)
            h['save_continue'](label)
            proof.append(dict(map=name, point=point, shot=shot, label=label, sha256=digest(out/(label+'.sav'))))
        (out/'proof.json').write_text(json.dumps(proof, indent=2)+'\n')
        assert digest(a.save)==old_save
        h['finish']()
        return
    d = h['d']
    walk, go, current, pos, key, read, sb, syms, lib, facing = (
        h[k] for k in ('walk','go','current','pos','key','read','sb','syms','lib','facing'))
    checks = []
    snapshot = out/'private-replay.snapshot'

    def record(test, **extra):
        checks.append(dict(test=test, map=current(), position=pos(), **extra))

    def advance(n, button=0):
        h['g']['frames'](n,button)

    def photo(label):
        h['shot'](label)
        found, total = visible_pixels(out/(label+'.png'), syms, read)
        assert found == total, (label, found, total)
        record('Joe fully visible', image=label, pixels=total)

    def approaches(name, target):
        for dx,dy,button in STEPS:
            p = (target[0]-dx,target[1]-dy)
            if d['safe'](name,p) and p not in d['active_warps'](name):
                yield p, button

    def away():
        x,y = pos()
        for point,button in approaches(current(), (x,y)):
            if d['path'](current(),point) == [point]:
                walk(point)
                return point
        raise AssertionError((current(), pos(), 'no walk away'))

    def traverse(source, point, destination, landing):
        trials = list(approaches(source, point))
        assert trials, (source,point)
        assert lib.emu_state(str(snapshot).encode(),0)
        for start, button in trials:
            assert lib.emu_state(str(snapshot).encode(),1)
            walk(start)
            for _ in range(3):
                advance(16,button)
                advance(180)
                if current()!=source:
                    break
            assert current()==destination, (source,start,point,current(),pos(),destination)
            at = pos()
            assert at[0]==landing[0] and abs(at[1]-landing[1])<=1, (destination, at, landing)
            direction=facing()
            assert direction in (1,2,3,4)
            step=away()
            record('threshold', origin=source, departure=start, door=point,
                   arrival=at, facing=direction, walk_away=step)
        assert lib.emu_state(str(snapshot).encode(),1)

    def inspect(name):
        go(name)
        walk(VIEWS[name])
        photo(name)
        if name == PARK_ROAD:
            walk((10,29)); photo('south-lodge-after')
            # A formerly isolated bank would block this sequence.
            for point in ((3,12),(3,6),(8,5),(2,6),(2,13)):
                walk(point)
            photo('Route35-shore')
        if name == GROUNDS:
            walk((15,5)); photo('Dome-vault')
            walk((14,12))
            def tour():
                walk((15,12))
                advance(16,UP);advance(190)
                assert current()==DOME
                walk((11,12))
            h['capture']('Dome-arrival', tour)
            go(GROUNDS)
        if name == TRACK:
            walk((12,13)); photo('Relay-lane')
        if not a.quick and name in OWNED:
            walk(VIEWS[name])
            h['save_continue'](name+'-cold')
            record('cold walk away', step=away())
        if not a.quick:
            for point in BLOCKS[name]:
                starts=list(approaches(name,point))
                assert starts,(name,point)
                for start, button in starts:
                    walk(start)
                    advance(24,button);advance(30)
                    assert (current(),pos()) == (name,start), (name,point,start,current(),pos())
                    record('blocked', obstacle=point, direction=button)
        for src,p,dst,q in LINKS:
            if src==name:
                traverse(src,p,dst,q)
            elif dst==name:
                traverse(dst,q,src,p)
        print('Walked', name, len(checks), 'records', flush=True)

    def operate(p, button, label, *, expected=None):
        walk(p);advance(1,button);advance(24)
        key(1);advance(165)
        assert read('sLockFieldControls',1), (current(),p,label)
        if expected is not None:
            assert h['memory'](syms['gStringVar4'],12) == h['memory'](syms[expected],12), (label,expected)
        h['shot'](label)
        h['close']()
        record('interaction', label=label, message=expected)

    def drinks():
        def task(name):
            return any(read(syms['gTasks']+40*i+4,1) and read(syms['gTasks']+40*i)==syms[name]|1
                       for i in range(16))

        def purse():
            stock=h['inventory_state']()
            return stock['money'],sum(v for item,v in stock['bag'] if item==35)
        walk((16,10))
        advance(1,UP);advance(24)
        for _ in range(4):
            if task('Task_ShopMenu'):
                break
            key(1);advance(150)
        assert task('Task_ShopMenu')
        money, water = purse()
        key(1);advance(300)
        assert task('Task_BuyMenu')
        h['shot']('Dome-refreshments')
        key(1);advance(300)
        assert task('Task_BuyHowManyDialogueHandleInput')
        for _ in range(3):
            key(1);advance(300)
        assert purse() == (money-200,water+1), (purse(), money, water)
        h['shot']('Dome-receipt')
        for _ in range(8):
            key(2);advance(170)
        h['close']()
        record('native Fresh Water purchase', price=200, acquired=1)

    def activities():
        go(TRACK)
        operate((11,10),UP,'Relay-coach')
        for i,point,button in ((0,(19,14),UP),(1,(4,14),UP),(2,(4,4),DOWN),(3,(19,4),DOWN),(4,(19,14),UP)):
            expected = 'BLPark_Miss' if i==0 else f'BLPark_Tag{i}'
            operate(point,button,'Relay-'+str(i),expected=expected)
            assert read(sb()+0x139E,2) == i%4
        walk((11,16))
        go(GALLERY)
        for x in (4,5,9,10,14,15):
            operate((x,6),UP,'Gallery-'+str(x))
        operate((3,4),UP,'Gallery-curator')
        go(DOME)
        operate((8,8),UP,'Dome-guide')
        drinks()
        go(GROUNDS)
        operate((13,13),UP,'Dome-notice')
        operate((10,21),UP,'Warmup')
        operate((23,12),RIGHT,'Runner')
        operate((21,20),UP,'Exit-notice')
        go(PARK_GATE)
        operate((7,4),UP,'Interchange')
        operate((11,7),RIGHT,'Lodge-clerk')
        go(PARK)
        operate((10,31),UP,'Park-sign')
        go(PARK_ROAD)
        operate((11,7),LEFT,'Pond-sign')
        operate((9,29),UP,'South-sign')
        go(CITY_GATE)
        operate((4,6),LEFT,'City-guide')
        walk((3,10));advance(1,UP);advance(24);key(1);advance(220)
        assert read(syms['gMain']+4) != syms['CB2_Overworld']|1
        h['shot']('City-Atlas')
        for _ in range(3):
            key(2);advance(140)
        assert current() == CITY_GATE and not read('sLockFieldControls',1)
        record('native atlas')
        go(CITY)
        operate((20,10),UP,'City-sign')
        walk((23,10))
        photo('city-plaza-after')

    def legacy():
        proof = json.loads((a.legacy/'proof.json').read_text())
        assert {row['label'] for row in proof} == {'city-plaza','south-lodge','pond-lodge','park-lodge'}
        for row in proof:
            old=a.legacy/(row['label']+'.sav')
            assert digest(old)==row['sha256']
            trial=out/('copy-'+old.name)
            shutil.copyfile(old,trial)
            assert lib.emu_init(str(root/'pokeemerald.gba').encode()) and lib.emu_save(str(trial).encode(),1)
            advance(4500);key(8);advance(180);key(1);advance(300)
            assert current()==row['map'] and pos()!=tuple(row['point']), (row,current(),pos())
            landing=pos()
            assert d['safe'](current(), landing) and landing not in d['active_warps'](current()), (row,landing)
            d['write']('sWildEncountersDisabled',1,1)
            step=away()
            walk(tuple(row['shot']))
            photo(row['label']+'-after')
            assert digest(old)==row['sha256']
            record('ca4f6cef cold relocation', source_point=row['point'], old_digest=row['sha256'],
                   safe_landing=landing, walk_away=step)
            print('Legacy', current(), row['point'], '->', landing, flush=True)

    try:
        for location in VIEWS:
            inspect(location)
        activities()
        if a.legacy:
            legacy()
        go(CITY);walk((23,10))
        assert digest(a.save)==old_save
        print('Controller cases passed', len(checks), flush=True)
        h['finish'](dict(checks=checks, quick=a.quick))
    except Exception as failure:
        h['finish'](dict(checks=checks, quick=a.quick), error=repr(failure))
        raise


if __name__ == '__main__':
    main()
