#!/usr/bin/env python3
"""Cold-load an Olivine battery, tour the five Frontier facilities and return.

Use only a privately copied battery. Training answers, movement, doorways,
Save and Continue all run through the ordinary controller handlers. As in
the other network tours the harness suppresses random encounters in RAM.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from player_sprite_visibility import visible_pixels
from validate_frontier_courts import GATE, PARK, TOP, TOWER, VENUES, DRILLS

PROM = 'FrontierPromenade'
ROUTE = 'JohtoRoute40'
UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16
OFFSETS = ((0,1,UP), (0,-1,DOWN), (1,0,LEFT), (-1,0,RIGHT))
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument('--save', type=Path, required=True)
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--sha256', required=True)
    p.add_argument('--old-pier', type=Path, help='Optional three historical promenade batteries')
    p.add_argument('--capture-previous', action='store_true', help='Only record the previous empty lot with its actual older ROM')
    p.add_argument('--sweep', action='store_true', help='Bump every reachable side of every fixed obstacle in the new areas')
    a = p.parse_args()
    root, out = a.root.resolve(), a.output.resolve()
    rom = root/'pokeemerald.gba'
    source_hash = digest(a.save)
    assert digest(rom) == a.sha256
    out.mkdir(exist_ok=False, parents=True)
    with tempfile.TemporaryDirectory(prefix='courts-') as directory:
        private = Path(directory)
        trial = private/'trial.sav'
        shutil.copyfile(a.save, trial)
        walker = root/'crossroads/tools/johto_network_smoke.py'
        setup, delimiter, _ = walker.read_text().partition('plans=json.loads(')
        assert delimiter
        sys.argv = [walker.name, '--save', str(trial), '--output', str(private/'harness'),
                    '--library', str(a.library.resolve())]
        d = {'__name__':'__main__', '__file__':str(walker)}
        exec(compile(setup, str(walker), 'exec'), d)
        sys.excepthook = sys.__excepthook__
        d['dry_only'] = True
        (lib, read, syms, maps, current, pos, walk, frames, key, warp, close, safe,
         path, active, behavior, size, raw) = (
             d[k] for k in ('lib','read','syms','maps','current','pos','walk','frames','key',
                           'warp','close','safe','path','active_warps','behavior','size','raw'))
        rows, bumps, contacts, reloads = [], [], [], []
        captures = []

        def facing():
            index = read(syms['gPlayerAvatar']+5, 1)
            return read(syms['gObjectEvents']+index*36+24, 1) & 15

        def shot(title, player=True):
            image = out/(title+'.png')
            assert lib.emu_image(str(image).encode())
            if player:
                count, expected = visible_pixels(image, syms, read)
                assert count == expected, (current(), pos(), title, count, expected)
            captures.append(dict(image=image.name, name=current(), at=pos(), facing=facing()))

        def clear(point):
            return safe(current(),point) and point not in active(current())

        def step_away():
            x,y = pos()
            for dx,dy,_ in OFFSETS:
                nxt = x+dx,y+dy
                if clear(nxt) and path(current(),nxt) == [nxt]:
                    walk(nxt)
                    return nxt
            raise AssertionError((current(),pos(),'Trapped arrival'))

        def cross(i, side=0):
            src = current()
            e = maps[src]['warp_events'][i]
            # Walk laterally into the entry lane before pushing through
            # the doorway. A return mat is approached from the room side.
            if side:
                x,y = e['x'],e['y']
                y += -1 if behavior(src,x,y) == 0x65 else 1
                assert clear((x+side,y)) and clear((x,y)), (src,i,x,y,side)
                walk((x+side,y))
                walk((x,y))
            before, after = warp(i)
            end = pos()
            assert before == src and maps[after]['id'] == e['dest_map']
            dest = maps[after]['warp_events'][int(e['dest_warp_id'])]
            x,y = dest['x'],dest['y']
            mb = behavior(after,x,y)
            assert (mb==0x60 and end==(x,y+1)) or (mb in (0x61,0x65) and end==(x,y)), (src,i,after,end,(x,y),mb)
            if mb == 0x60:
                assert facing()==1, (after,end,facing())
            elif mb == 0x65:
                assert facing()==2, (after,end,facing())
            rows.append(dict(source=src, index=i, destination=after, arrival=end,
                             facing=facing(), lateral=side, walk_away=step_away()))

        def press_at(point, direction):
            walk(point)
            frames(1,direction)
            frames(30)
            assert pos()==point
            key(1)

        def speak(x,y,label):
            if behavior(current(), x,y+1)==0x80:
                candidates = [(x,y+2,UP)]
            else:
                candidates = [(x+dx,y+dy,k) for dx,dy,k in OFFSETS]
            px,py,k = next((u,v,key) for u,v,key in candidates if clear((u,v)))
            press_at((px,py), k)
            frames(135)
            assert read('sLockFieldControls',1), (current(),label)
            expected = syms[label+'_Text']
            assert bytes(read(syms['gStringVar4']+i,1) for i in range(14)) == bytes(
                read(expected+i,1) for i in range(14)), (current(),label,'Unexpected response')
            shot(label,False)
            close()
            contacts.append(label)

        def drill(n):
            x,y = DRILLS[n]
            correct = 1 if n in ('FrontierBattleHall',TOP) else 2
            for answer,result in ((3-correct,'Retry'),(correct,'Answer')):
                side = 1 if result == 'Answer' else 0
                walk((x+side,y+1))
                frames(1,UP)
                frames(25)
                shot(n+'-monitor-'+str(side))
                key(1)
                for _ in range(24):
                    if any(read(syms['gTasks']+40*i+4,1) and
                           read(syms['gTasks']+40*i)==syms['Task_HandleYesNoInput']|1 for i in range(16)):
                        break
                    frames(30)
                else:
                    raise AssertionError((n,'No choice appeared'))
                frames(15)
                key(answer)
                frames(165)
                label = n+'_Drill_'+result
                expect = syms[label]
                assert bytes(read(syms['gStringVar4']+i,1) for i in range(14)) == bytes(
                    read(expect+i,1) for i in range(14)), label
                shot(label, False)
                close()
                contacts.append(label)
            step_away()

        def check_solids(n):
            w,h = size[n]
            todo = set()
            for i,tile in enumerate(raw[n]):
                x,y = i%w,i//w
                if not tile&0xc00:
                    continue
                if n==PROM and not (9<=x<=11 and 7<=y<=10):
                    continue
                if not a.sweep and n!=PROM and tile in (0x601,0x60D,0x60E,0x60F):
                    continue
                if not a.sweep and n==PARK and tile in (0x4C6,0x4C7) and (x,y) not in ((13,13),(13,18),(28,13)):
                    continue
                for dx,dy,k in OFFSETS:
                    if clear((x+dx,y+dy)):
                        todo.add((x+dx,y+dy,k,x,y))
            while todo:
                sx,sy = pos()
                probe = min(todo, key=lambda p:(abs(sx-p[0])+abs(sy-p[1]),p))
                px,py,k,x,y = probe
                walk((px,py))
                frames(32,k)
                frames(19)
                assert current()==n and pos()==(px,py), (n,probe,pos())
                bumps.append([n,px,py,k,x,y])
                todo.remove(probe)
            print('Obstacle approaches',n,sum(row[0]==n for row in bumps),flush=True)

        def check_area():
            n=current()
            for e in maps[n]['object_events']+maps[n]['bg_events']:
                if not e['script'].endswith('_Drill'):
                    speak(e['x'],e['y'],e['script'])
            if n in DRILLS:
                drill(n)
            check_solids(n)
            print('Tour',n,'PASS',flush=True)

        def boot(battery):
            assert lib.emu_init(str(rom).encode()) and lib.emu_save(str(battery).encode(),1)
            frames(4500)
            key(8)
            frames(180)
            key(1)
            frames(300)
            assert read(syms['gMain']+4) == syms['CB2_Overworld']|1
            d['write']('sWildEncountersDisabled',1,1)

        def save_continue(battery):
            place = current(),pos()
            key(8)
            frames(90)
            for _ in range(12):
                if read(syms['sCurrentStartMenuActions']+read('sStartMenuCursorPos',1),1)==5:
                    break
                key(DOWN)
            else:
                raise AssertionError('Save action missing')
            key(1)
            for _ in range(8):
                frames(180)
                key(1)
            for _ in range(3):
                frames(120)
                key(2)
            assert lib.emu_save(str(battery).encode(),0)
            boot(battery)
            assert place == (current(),pos()), (place, current(),pos())
            reloads.append(dict(map=current(),at=pos()))
            shot(current()+'-Continue-'+str(len(reloads)))

        def movie(fn):
            folder = private/'frames'
            folder.mkdir()
            i=0
            def record(count=60,buttons=0):
                nonlocal i
                while count:
                    batch = min(count,6)
                    frames(batch,buttons)
                    count -= batch
                    assert lib.emu_image(str(folder/f'{i:04d}.png').encode())
                    i+=1
            d['frames'] = record
            try:
                fn()
            finally:
                d['frames'] = frames
            subprocess.run(['ffmpeg','-loglevel','error','-framerate','10','-i',str(folder/'%04d.png'),
                            '-filter_threads','1','-threads','1','-vf','scale=480:320:flags=neighbor',
                            '-pix_fmt','yuv420p',str(out/'Frontier-Tower.mp4')],check=True)

        assert current()=='OlivineCity'
        walk((0,36))
        frames(16,LEFT)
        frames(180)
        assert current()==ROUTE and pos()==(31,26)
        for x in (18,19,20):
            walk((x,0))
            frames(16,UP)
            frames(180)
            assert current()==PROM and pos()==(x,23)
            if x!=20:
                walk((x,22))
                walk((x,23))
                frames(16,DOWN)
                frames(180)
                assert current()==ROUTE and pos()==(x,0)
        if a.capture_previous:
            assert GATE not in maps
            walk((10,11))
            shot('Frontier-Pier-Gate')
            for x,y in ((10,8),(10,9),(9,10)):
                walk((x,y))
                save_continue(out/f'pier-previous-{x}-{y}.sav')
            assert digest(a.save)==source_hash
            return
        walk((10,11))
        shot('Frontier-Pier-Gate')
        speak(9,10,'Courts_Front')
        speak(16,10,'FrontierGallerySign')
        cross(0,1)
        speak(14,5,'FrontierVisitorDesk')
        speak(9,9,'FrontierRescueCase')
        cross(0)
        check_solids(PROM)
        cross(1,1)
        walk((7,7))
        shot(GATE)
        walk((3,3))
        shot('under-plant')
        check_area()
        for i in (0,1):
            cross(i,1 if i==1 else -1)
            cross(1,1)
        cross(2,1)
        for i in (2,3):
            cross(0,1)
            cross(i,1 if i==3 else -1)
        walk((20,12))
        shot(PARK)
        # Both hedge blocks must stop movement while leaving the top of
        # Joe's sprite visible from the neighboring square to the south.
        for x,y,hedge in ((13,14,0x4C6),(14,14,0x4C7),(12,6,0x4C6),(13,6,0x4C7)):
            assert raw[PARK][(y-1)*size[PARK][0]+x] == hedge
            walk((x,y))
            frames(32,UP)
            frames(25)
            assert current()==PARK and pos()==(x,y)
            shot(f'{PARK}-hedge-{x}-{y}')
        check_area()
        for i,(n,(x,y),_,index,_) in enumerate(VENUES[1:],1):
            walk((x,y+2))
            shot(n+'-outside')
            if n==TOWER:
                movie(lambda:cross(i))
            else:
                cross(i)
            w,h=size[n]
            walk((w//2,h-4))
            shot(n)
            check_area()
            if n==TOWER:
                cross(0)
                walk((9,9))
                shot(TOP)
                check_area()
                save_continue(private/'tower.sav')
                cross(0)
            cross(index,-1)
            cross(i,1)
            cross(index+1,1)
        cross(0)
        cross(1)
        walk((20,23))
        frames(16,DOWN)
        frames(180)
        assert current()==ROUTE and pos()==(20,0)
        walk((31,26))
        frames(16,RIGHT)
        frames(180)
        assert current()=='OlivineCity'
        walk((3,36))
        shot('Frontier-Olivine-return')
        if a.old_pier:
            for x,y in ((10,8),(10,9),(9,10)):
                fixture=a.old_pier/f'pier-previous-{x}-{y}.sav'
                check=digest(fixture)
                shutil.copyfile(fixture,trial)
                boot(trial)
                assert current()==PROM and pos()!=(x,y) and clear(pos())
                shot(f'Frontier-old-{x}-{y}')
                reloads.append(dict(map=current(),old=[x,y],at=pos(),sha256=check,away=step_away()))
                walk((10,10))
                cross(1)
                cross(0)
                assert digest(fixture)==check
        assert digest(a.save)==source_hash and digest(rom)==a.sha256
        report=dict(rom_sha256=a.sha256,battery_sha256=source_hash,warp_trials=rows,interactions=contacts,
                    bumps=bumps,sweep=a.sweep,save_continue=reloads,screenshots=captures,lanes=[18,19,20],
                    method='Cold Continue from private copies and controller input. Wild encounter suppression in test RAM.')
        (out/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
        print('PASS',len(rows),'crossings',len(contacts),'interactions',len(bumps),'bumps',len(reloads),'cold Continues')


if __name__=='__main__':
    main()
