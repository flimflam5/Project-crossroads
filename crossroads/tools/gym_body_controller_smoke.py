#!/usr/bin/env python3
"""Fly to every Gym and challenge its newly solid roof from clear adjacent tiles."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from build_eight_gym_integration import GYM_BODY
from player_sprite_visibility import visible_pixels


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--before', action='store_true', help='Reproduce the ca4f6cef walk-through')
    parser.add_argument('--doors', action='store_true')
    parser.add_argument('--legacy', type=Path, help='Private battery fixture directory from a previous --before run')
    parser.add_argument('--record', action='store_true')
    a=parser.parse_args()
    out, root, battery, library = (p.resolve() for p in (a.output,a.root,a.save,a.library))
    assert digest(root/'pokeemerald.gba') == a.rom_sha256
    if a.before:
        assert a.rom_sha256=='ca4f6cefc4d978edaa390794f1332d08d556d52b8c529d7cf39521ab903dc006'
    original=digest(battery)
    out.mkdir(parents=True,exist_ok=False)
    legacy=a.legacy.resolve() if a.legacy else None
    os.chdir(root)
    source=root/'crossroads/tools/johto_fly_smoke.py'
    sys.path.insert(0,str(source.parent))
    copy=out/'input-copy.sav'
    shutil.copyfile(battery,copy)
    sys.argv=[str(source),'--library',str(library),'--save',str(copy),'--output',str(out/'fly')]
    harness={'__file__':str(source),'__name__':'__main__'}
    text,marker,_=source.read_text().partition('for name,heal_id in destinations.items():')
    assert marker
    exec(compile(text,str(source),'exec'),harness)
    d=harness['d']
    g=d['walk'].__globals__
    g['dry_only']=True
    g['route_cache'].clear()
    read,key,frames,walk,warp,current,pos,syms,lib=(d[k] for k in (
        'read','key','frames','walk','warp','current','pos','syms','lib'))
    plans=json.loads((root/'crossroads/art/eight_gyms_v1/integration.json').read_text())['cities']
    assert set(plans)==set(GYM_BODY) and len(plans)==8
    cases=[]
    doors=[]
    movie=out/'clip'
    movie.mkdir()
    frame=0
    report=dict(rom_sha256=a.rom_sha256,old_save_sha256=original,prior=a.before,checks=cases,doors=doors,
                method='Normal cold Continue and R kit. Party menu Fly, D-pad movement. Only encounter suppression in test RAM.')
    def capture(name):
        path=out/(name+'.png')
        assert lib.emu_image(str(path).encode())
        found,total=visible_pixels(path,syms,read)
        return dict(image=path.name,visible=found,opaque=total)

    def progress_digest():
        count=read(read('gPlayerPartyCountPtr'),1)
        digest_data=bytes(read(read('gPlayerPartyPtr')+i,1) for i in range(count*100))
        digest_data+=bytes(read(read('gPokemonStoragePtr')+i,1) for i in range(0x83D0))
        digest_data+=bytes(harness['badges']())
        digest_data+=read(d['sb']()+0x1590,2).to_bytes(2,'little')
        return hashlib.sha256(digest_data).hexdigest()

    def save_old(city):
        xy=pos()
        first=progress_digest()
        harness['menu_action'](5)
        for _ in range(8):
            key(1);frames(180)
        for _ in range(3):
            key(2);frames(180)
        assert read(syms['gMain']+4)==syms['CB2_Overworld']|1
        path=out/(city+'.sav')
        assert lib.emu_save(str(path).encode(),0)
        return dict(point=xy,sha256=digest(path),progress_sha256=first)

    def fly(city):
        target=next(i for i,n in enumerate(harness['atlas']['nodes']) if n['name']==city)
        harness['open_fly']()
        for _ in range(len(harness['destinations'])):
            if read('sAtlasSelection',1)==target:break
            key(16)
        assert read('sAtlasSelection',1)==target
        key(1)
        for _ in range(35):
            frames(60)
            if read(syms['gMain']+4)==syms['CB2_Overworld']|1 and current()==city and not read('sLockFieldControls',1):
                break
        frames(80)
        arrival=next(h for h in harness['heals'] if h['id']==harness['destinations'][city])
        assert (current(),pos())==(city,(arrival['x'],arrival['y']))
        assert harness['badges']()==harness['beforebadges']

    def move(ticks,button,record):
        nonlocal frame
        if not record:
            frames(ticks,button)
            return
        while ticks:
            step=min(4,ticks)
            frames(step,button)
            assert lib.emu_image(str(movie/f'{frame:05}.png').encode())
            frame+=1
            ticks-=step

    for city,rows in GYM_BODY.items():
        fly(city)
        plan=plans[city]
        x,y=plan['origin']
        mask={(x+i,y+j) for j,lo,hi in rows for i in range(lo,hi+1)}
        top=y+rows[0][0]
        targets=[]
        # Same center north approach on both revisions. Also probe both side
        # faces at every depth and the other clear northern approaches.
        for point in sorted(mask,key=lambda p:(p!=(x+3,top),p[1],p[0])):
            for dx,dy,button in ((0,1,128),(1,0,16),(-1,0,32),(0,-1,64)):
                start=point[0]-dx,point[1]-dy
                if start in mask or start in d['active_warps'](city) or d['path'](city,start) is None:
                    continue
                if a.before and (button!=128 or point!=(x+3,top)):
                    continue
                targets.append((start,point,button))
        assert targets and targets[0][1]==(x+3,top) and targets[0][2]==128,(city,targets)
        for ordinal,(start,point,button) in enumerate(targets):
            walk(start)
            record=a.record and ordinal==0
            move(20,0,record)
            move(16,button,record)
            move(32,0,record)
            assert current()==city and pos()==(point if a.before else start),(city,start,point,pos())
            row=dict(city=city,point=point,start=start,button=button,actual=pos())
            if ordinal==0:
                row.update(capture(city+'-north'))
                if a.before:
                    walk((x+3,y+4))
                    row['deep']=capture(city+'-inner')
                    assert row['deep']['visible']==0, (city, 'old occlusion not reproduced')
                    row['battery']=save_old(city)
                else:
                    assert row['visible']>0,(city,'hidden behind roof')
            elif not a.before:
                row.update(capture(f'{city}-edge-{ordinal}'))
                assert row['visible']>0,(city,start,'hidden at edge')
            # A free step is required after the blocked attempt. Do not count
            # another blocked press or a view of a newly entered map.
            candidates=[(start[0]+u,start[1]+v,k) for u,v,k in ((0,-1,64),(1,0,16),(-1,0,32),(0,1,128))]
            if a.before:
                walk(start)
            for tx,ty,away in candidates:
                if (tx,ty) in mask or (tx,ty) in d['active_warps'](city) or d['path'](city,(tx,ty))!=[(tx,ty)]:
                    continue
                move(16,away,record);move(28,0,record)
                assert (current(),pos())==(city,(tx,ty)),(city,pos(),(tx,ty))
                row['walk_away']=pos()
                break
            assert 'walk_away' in row,(city,row)
            cases.append(row)
        if a.doors:
            for side,ordinal in enumerate(plan['exterior_warps']):
                warp(ordinal)
                assert current()==plan['interior']
                interior=pos()
                walk((interior[0],interior[1]-1))
                warp(side)
                assert current()==city and pos()[0]==plan['doors'][side][0]
                arrival=pos()
                walk((arrival[0],arrival[1]+1))
                doors.append(dict(city=city,ordinal=ordinal,inside=interior,return_position=arrival,step=pos()))
        print('Gym',city,len(targets),'collision approaches',cases[-len(targets)],flush=True)
        (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    if legacy:
        proof=json.loads((legacy/'results.json').read_text())
        assert proof['prior'] and proof['rom_sha256'].startswith('ca4f6cef') and len(proof['checks'])==8
        report['legacy']=[]
        for row in proof['checks']:
            city,before=row['city'],row['battery']
            source_save=legacy/(city+'.sav')
            assert digest(source_save)==before['sha256']
            private=out/(city+'-old-copy.sav')
            shutil.copyfile(source_save,private)
            assert lib.emu_init(str(root/'pokeemerald.gba').encode()) and lib.emu_save(str(private).encode(),1)
            frames(4500);key(8);frames(180);key(1);frames(300)
            assert read(syms['gMain']+4)==syms['CB2_Overworld']|1
            assert current()==city and pos()!=tuple(before['point'])
            assert d['safe'](city,pos()) and pos() not in d['active_warps'](city)
            assert progress_digest()==before['progress_sha256']
            proof_image=capture(city+'-legacy')
            assert proof_image['visible']>0, (city,'old save hidden',pos())
            landing=pos()
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                end=(landing[0]+dx,landing[1]+dy)
                if end not in d['active_warps'](city) and d['path'](city,end)==[end]:
                    walk(end)
                    break
            assert pos()!=landing and digest(source_save)==before['sha256']
            report['legacy'].append(dict(city=city,old=before['point'],arrival=landing,
                                         step=pos(),image=proof_image,party_boxes_starter_badges=True))
            print('Legacy',city,before['point'],'->',landing,'walked to',pos(),flush=True)
            (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    assert digest(root/'pokeemerald.gba')==a.rom_sha256 and digest(battery)==original
    if frame:
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-framerate','15',
                        '-i',str(movie/'%05d.png'),'-vf','scale=480:320:flags=neighbor',
                        '-pix_fmt','yuv420p',str(out/'Gym-north-approaches.mp4')],check=True)
    print('Passed',len(cases),'collision cases and',len(doors),'Gym door returns',flush=True)


if __name__=='__main__':
    main()
