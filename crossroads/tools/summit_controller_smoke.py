"""Exercise the Blackthorn service counters, roof collision and summit tour."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from player_sprite_visibility import visible_pixels


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--library',type=Path,required=True)
    p.add_argument('--rom-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--before',action='store_true',help='Reproduce roof walking on the ca4f6cef build')
    p.add_argument('--legacy-roof',action='store_true')
    p.add_argument('--services',action='store_true',help='Disposable bag fixture for PC selection and cancel')
    p.add_argument('--edges',action='store_true',help='Sweep all five street-level building perimeters and Gym')
    p.add_argument('--record',action='store_true',help='Record controller movement as silent MP4 using ffmpeg')
    p.add_argument('--hedges',action='store_true',help='Measure hedge visibility and collision in Blackthorn and at the ridge seam')
    a=p.parse_args()
    r=a.root.resolve()
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    rom=r/'pokeemerald.gba'
    assert digest(rom)==a.rom_sha256
    original=digest(a.save)
    driver=r/'crossroads/tools/johto_network_smoke.py'
    code,marker,_=driver.read_text().partition('plans=json.loads(')
    assert marker
    sys.path.insert(0,str(driver.parent))
    results=dict(rom_sha256=a.rom_sha256,save_sha256=original,
                 setup='Native controller input after copied battery Continue. Random battles disabled in test RAM only.',
                 reproduction=a.before,cases=[])
    cases=results['cases']
    with tempfile.TemporaryDirectory(prefix='blackthorn-summit-') as tmp:
        private=Path(tmp)
        copy=private/'input.sav'
        shutil.copyfile(a.save,copy)
        sys.argv=[str(driver),'--save',str(copy),'--library',str(a.library.resolve()),
                  '--output',str(private/'runner')]
        game={'__name__':'__main__','__file__':str(driver)}
        exec(compile(code,str(driver),'exec'),game)
        game['dry_only']=True
        frames,key,read,pos,current,walk,warp,lib,syms,maps,sb=(game[n] for n in (
            'frames','key','read','pos','current','walk','warp','lib','syms','maps','sb'))
        def image(name):
            path=out/(name+'.png')
            assert lib.emu_image(bytes(path))
            return path

        def failed(kind,error,trace):
            image('failure')
            sys.__excepthook__(kind,error,trace)
        sys.excepthook=failed

        def checkpoint(name,**details):
            record=dict(test=name,map=current(),xy=pos(),image=image(name).name,**details)
            cases.append(record)
            print(name,current(),pos(),details,flush=True)
            results['traversals']=game['warp_trials']
            assert digest(a.save)==original
            (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')

        @contextmanager
        def clip(name):
            nonlocal frames
            if not a.record:
                yield
                return
            prefix=private/name
            prefix.mkdir()
            clock=0
            original_frames=frames
            # Keep the same input duration while sampling every fourth native frame.
            def capture(n=60,k=0):
                nonlocal clock
                while n:
                    count=min(n,4-clock%4)
                    original_frames(count,k)
                    clock+=count
                    n-=count
                    if clock%4==0:
                        assert lib.emu_image(bytes(prefix/f'{clock//4:04d}.png'))
            frames=game['frames']=capture
            try:
                yield
            finally:
                frames=game['frames']=original_frames
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','15','-i',
                            str(prefix/'%04d.png'),'-vf','scale=480:320:flags=neighbor',
                            '-pix_fmt','yuv420p','-threads','1','-movflags','+faststart',
                            str(out/f'{name}.mp4')],check=True)

        def player(name):
            return visible_pixels(image(name),syms,read)

        def payload():
            count=read(read('gPlayerPartyCountPtr'),1)
            data=bytes(read(read('gPlayerPartyPtr')+i,1) for i in range(count*100))
            boxes=bytes(read(read('gPokemonStoragePtr')+i,1) for i in range(0x83d0))
            enckey=read(read('gSaveBlock2Ptr')+0xac)
            inventory=tuple((read(sb()+0x560+4*i,2),read(sb()+0x562+4*i,2)^(enckey&65535)) for i in range(186))
            return read(sb()+0x1590,2),data,boxes,inventory,read(sb()+0x490)^enckey

        def save(path):
            frames(80)
            key(8)
            frames(90)
            for _ in range(12):
                if read(syms['sCurrentStartMenuActions']+read('sStartMenuCursorPos',1),1)==5:
                    break
                key(128)
            else:
                raise AssertionError('Save action unavailable')
            key(1)
            for _ in range(8):
                frames(180)
                key(1)
            for _ in range(3):
                frames(120)
                key(2)
            assert read(syms['gMain']+4)==syms['CB2_Overworld']|1
            assert lib.emu_save(bytes(path),0)

        def cold():
            path=private/'summit.sav'
            initial=current(),pos(),payload()
            save(path)
            assert lib.emu_init(bytes(rom)) and lib.emu_save(bytes(path),1)
            frames(4500)
            assert read(syms['gMain']+4)==syms['CB2_BlackLedgerTitle']|1
            key(8)
            frames(180)
            key(1)
            frames(300)
            assert read(syms['gMain']+4)==syms['CB2_Overworld']|1
            assert (current(),pos(),payload())==initial
            game['write']('sWildEncountersDisabled',1,1)
            checkpoint('summit-cold-continue',preserved_starter_party_boxes_bag_money=True)

        def bump(point,direction,label):
            walk(point)
            frames(16,direction)
            frames(70)
            assert pos()==point,(label,point,pos())
            checkpoint(label)

        def roof(x,y,label):
            start=x,y-1
            walk(start)
            frames(16,128)
            frames(90)
            expect=(x,y) if a.before else start
            assert pos()==expect,(label,expect,pos())
            visible,total=player(label+'-roof')
            if a.before:
                assert visible<total,(label,visible,total)
            else:
                assert visible==total,(label,visible,total)
            checkpoint(label+'-roof',visible=visible,total=total)

        def hedge(x,y,label):
            if not a.hedges:
                return
            city=current()
            width=game['size'][city][0]
            assert game['raw'][city][(y-1)*width+x]==0x4c6
            walk((x,y+1))
            with clip(label):
                walk((x,y))
                frames(16,64)
                frames(70)
                assert current()==city and pos()==(x,y),(label,current(),pos())
                visible,total=player(label)
                assert visible==total,(label,visible,total)
                checkpoint(label,visible=visible,total=total,blocked=(x,y-1))
                walk((x,y+1))

        def run():
            assert current()=='BlackthornCity'
            checkpoint('old-continue')
            if a.services:
                services()
                return
            if a.edges:
                edges()
                return
            if a.legacy_roof:
                assert pos() not in ((10,29),(24,15)) and game['safe'](current(),pos()),pos()
                walk((13,28))
                checkpoint('escaped-old-roof')
                return
            hedge(6,30,'city-hedge')
            for x,y,label in ((10,29,'center'),(10,18,'workshop'),(35,17,'residence'),(35,29,'mart')):
                roof(x,y,label)
                if a.before and label=='center':
                    save(out/'roof.private.sav')
            walk((24,11))
            with clip('gym-approach'):
                walk((24,13))
                for _ in range(2):
                    frames(16,128)
                    frames(80)
            assert pos()==((24,15) if a.before else (24,13)),pos()
            visible,total=player('gym-roof')
            assert visible==(0 if a.before else total),(visible,total)
            checkpoint('gym-roof',visible=visible,total=total)
            if a.before:
                save(out/'gym.private.sav')
                return
            roof(15,29,'move-house')
            tour()

        def services():
            # Isolate a single HEART SCALE in the tester's disposable RAM.
            # The save made during the summit tour is in another test process.
            assert read(read('gPlayerPartyCountPtr'),1)>0
            walk((15,33))
            assert warp(8)[1]=='BlackthornMoveHouse'
            def yesno():
                return any(read(syms['gTasks']+40*i)==syms['Task_HandleYesNoInput']|1
                           and read(syms['gTasks']+40*i+4,1) for i in range(16))
            def selecting():
                return read(syms['gMain']+4)==syms['CB2_PokeStorage']|1
            def bag():
                key16=read(read('gSaveBlock2Ptr')+0xac,2)
                return [(read(sb()+0x560+4*i,2),read(sb()+0x562+4*i,2)^key16) for i in range(186)]
            if not any(i==152 and q for i,q in bag()):
                free=next(i for i in range(30) if bag()[i][0]==0)
                game['write'](sb()+0x560+free*4,152,2)
                game['write'](sb()+0x562+free*4,read(read('gSaveBlock2Ptr')+0xac,2)^1,2)
                results['fixture']='Temporary HEART SCALE in empty emulated item slot. Test process discarded without saving.'
            for x,label in ((3,'reminder'),(11,'deleter')):
                walk((x,6))
                frames(36)
                frames(1,64)
                frames(32)
                before=payload(),bag()
                for _ in range(10):
                    key(1)
                    frames(120)
                    if yesno():
                        break
                assert yesno(),(label,'no prompt')
                checkpoint(label+'-yesno')
                for _ in range(6):
                    key(1)
                    frames(150)
                    if selecting():
                        break
                assert selecting(),(label,'No party or PC selector')
                checkpoint(label+'-choose')
                for _ in range(10):
                    key(2)
                    frames(160)
                    if read(syms['gMain']+4)==syms['CB2_Overworld']|1 and not read('sLockFieldControls',1):
                        break
                assert not read('sLockFieldControls',1)
                assert before==(payload(),bag()),(label,'Canceled service changed party, boxes or bag')
                checkpoint(label+'-cancel')
            assert warp(0)[1]=='BlackthornCity'
            walk((15,34))

        def edges():
            # Attempt every wall edge reachable by foot on the five facades.
            for x,y in ((8,29),(8,18),(34,17),(34,29),(14,29)):
                tested=[]
                outline=[(x+i,y-1,128) for i in range(4)]
                outline += [(x+4,y+i,32) for i in range(4)]
                outline += [(x+i,y+4,64) for i in (3,2,0)]  # skip the active entrance
                outline += [(x-1,y+i,16) for i in reversed(range(4))]
                for px,py,k in outline:
                    if not game['safe'](current(),(px,py)):
                        continue
                    walk((px,py))
                    frames(16,k)
                    frames(40)
                    assert pos()==(px,py) and current()=='BlackthornCity',(x,y,px,py,k,pos())
                    tested.append((px,py,k))
                checkpoint(f'facade-{x}-{y}',bumps=tested)
            gym=[(x,13,128) for x in range(22,28)]
            gym += [(28,y,32) for y in range(14,18)]
            gym += [(x,18,64) for x in (27,26,22)]  # plaque at 23, two doors at 24 and 25
            gym += [(21,y,16) for y in reversed(range(14,18))]
            for px,py,k in gym:
                walk((px,py))
                frames(16,k)
                frames(60)
                assert pos()==(px,py) and current()=='BlackthornCity',(px,py,k,pos())
            checkpoint('gym-perimeter',bumps=gym)

        def interaction(point,direction,label,advance=0):
            walk(point)
            frames(36)
            frames(1,direction)
            frames(24)
            key(1)
            frames(300)
            assert read('sLockFieldControls',1),(label,'No interaction')
            for _ in range(advance):
                key(1)
                frames(130)
            checkpoint(label)
            for _ in range(14):
                if not read('sLockFieldControls',1):
                    return
                key(2)
                frames(100)
            raise AssertionError((label,'Did not release controls'))

        def cross(index,dest,arrival=None):
            assert warp(index)[1]==dest
            if arrival is not None:
                assert pos()==arrival,(dest,pos(),arrival)
            frames(60)

        def ladders(first,ordinal,second):
            # Step onto each accessible side separately, returning on the far
            # ladder from the same side. Both active anchors stay unchanged.
            def point(entry):
                return entry['x'],entry['y']
            here=point(maps[first]['warp_events'][ordinal])
            there=point(maps[second]['warp_events'][0])
            for dx,dy,k in ((0,1,64),(-1,0,16),(1,0,32),(0,-1,128)):
                for start,end,source,target in ((here,there,first,second),(there,here,second,first)):
                    assert current()==source
                    p=start[0]+dx,start[1]+dy
                    assert game['safe'](source,p),(source,p)
                    walk(p)
                    for _ in range(2):
                        frames(16,k)
                        frames(190)
                        if current()!=source:
                            break
                    assert (current(),pos())==(target,end),(source,p,target,current(),pos())
                    cases.append(dict(test='stair-direction',source=source,approach=p,
                                      button=k,destination=current(),arrival=pos()))

        def crossing(dest):
            source=current()
            edge=next(e for e in maps[source]['connections'] if e['map']==maps[dest]['id'])
            game['border'](edge)
            assert current()==dest
            cases.append(dict(test='scroll',source=source,destination=current(),arrival=pos()))

        def tour():
            bump((13,30),16,'move-house-west')
            bump((18,30),32,'move-house-east')
            bump((16,33),64,'move-house-front')
            interaction((14,34),64,'move-house-sign')
            # Preserve both approach directions even with a plaque near the front.
            for lateral in ((16,33),(15,34)):
                walk(lateral)
                walk((15,33))
                checkpoint('move-house-exterior')
                cross(8,'BlackthornMoveHouse',(7,11))
                walk((7,7))
                if lateral==(16,33):
                    checkpoint('move-house-inside')
                    bump((2,6),64,'left-counter')
                    bump((12,6),64,'right-counter')
                    interaction((7,4),64,'service-board')
                    interaction((3,6),64,'reminder')
                    interaction((11,6),64,'deleter')
                    interaction((11,9),16,'visitor')
                walk((6 if lateral==(16,33) else 8,10))
                cross(0,'BlackthornCity',(15,33))
                walk((15,34))
            for entry,leave in ((2,0),(7,1)):
                x=24+leave
                walk((25-leave,18))
                cross(entry,'BlackthornCity_Gym',(6+leave,19))
                if not leave:
                    walk((12,5))
                    checkpoint('gym-lower')
                    ladders('BlackthornCity_Gym',2,'BlackthornGymLoft')
                    cross(2,'BlackthornGymLoft',(16,13))
                    interaction((15,11),16,'loft-start')
                    for p in ((15,5),(12,5),(12,9),(8,9),(8,5),(4,5),(4,12),(10,12)):
                        walk(p)
                        if p==(8,9):
                            checkpoint('loft-circuit')
                    interaction((10,12),128,'loft-finish')
                    interaction((4,12),32,'loft-coach')
                    interaction((13,4),64,'loft-runner')
                    bump((9,6),16,'loft-bench')
                    cross(0,'BlackthornCity_Gym',(12,4))
                walk((6+leave,18))
                cross(leave,'BlackthornCity',(x,18))
                walk((x,19))
            cross(6,'DragonsDen_1F')
            cross(0,'DragonsDen_2F')
            interaction((22,9),64,'den-shrine-sign')
            ladders('DragonsDen_2F',1,'DragonsDenShrine')
            cross(1,'DragonsDenShrine',(10,14))
            walk((2,11))
            bump((4,11),128,'shrine-west-pool')
            walk((18,10))
            bump((15,10),64,'shrine-east-pool')
            interaction((14,7),64,'shrine-keeper')
            interaction((6,7),64,'shrine-table')
            bump((10,6),64,'shrine-altar')
            interaction((10,6),64,'shrine-bell')
            walk((10,7))
            checkpoint('lantern-shrine')
            cross(0,'DragonsDen_2F',(20,8))
            cross(0,'DragonsDen_1F')
            cross(1,'BlackthornCity')
            crossing('JohtoRoute45')
            hedge(21,37,'route-hedge')
            crossing('LedgerSilverRidge')
            hedge(6,12,'ridge-hedge')
            cross(0,'LedgerSilverCave_1F')
            cross(1,'LedgerSilverCave_2F')
            interaction((21,6),64,'outlook')
            ladders('LedgerSilverCave_2F',1,'LedgerSilverSummit')
            cross(1,'LedgerSilverSummit',(15,22))
            interaction((17,23),64,'summit-return')
            walk((8,20))
            bump((6,16),32,'summit-fir')
            with clip('summit-climb'):
                walk((12,16))
                walk((12,10))
            interaction((11,9),32,'summit-climber')
            bump((15,8),64,'summit-cliff')
            interaction((16,9),64,'summit-flag')
            walk((16,10))
            frames(240)
            checkpoint('silver-summit')
            cold()
            for p in ((22,10),(22,17),(24,17),(24,20),(16,20)):
                walk(p)
            cross(0,'LedgerSilverCave_2F',(22,8))
            cross(0,'LedgerSilverCave_1F')
            cross(0,'LedgerSilverRidge')
            crossing('JohtoRoute45')
            crossing('BlackthornCity')
            walk((15,33))
            checkpoint('home-again')
        run()
        results['passed']=True
        checkpoint('done')
        assert digest(rom)==a.rom_sha256

if __name__=='__main__':
    main()
