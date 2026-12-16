"""Install New Bark Town and its seven HGSS floors with append-only new IDs."""
import json
from build_hgss_new_bark_art import ROOT, pack_set, pack, register, verify_inputs
from build_hgss_new_bark_rooms import NEW, ROOMS, mid, scene
from build_hgss_new_bark_town import TOWN,town_scene

OWNED={TOWN,*ROOMS}

def append_rooms(plans):
    seen={p['name'] for p in plans}
    for name in NEW:
        if name not in seen:plans.append(dict(name=name,parent=TOWN,kind='hgss',cluster='west',status='runtime-review-pending'))


def stage(write):
    verify_inputs()
    scenes={n:scene(n) for n in ROOMS};scenes[TOWN]=town_scene()
    out={};sets=[]
    for kind in ('Town','Lab','Home'):
        variants={tuple(cell[:2]) for s in scenes.values() if s['artset']==kind for cell in s['cells'] if isinstance(cell,tuple)}
        ids,path=pack_set(write,kind,variants);sets.append((kind,path))
        for name,s in scenes.items():
            if s['artset']!=kind:continue
            town=name==TOWN;w=s['w'];h=s['h']
            path='data/layouts/Hgss'+name
            lid='LAYOUT_HGSS_'+mid(name)[4:]
            l=dict(id=lid,name='Hgss'+name+'_Layout',width=w,height=h,
                   primary_tileset='gTileset_General' if town else 'gTileset_HgssNewBark'+kind,
                   secondary_tileset='gTileset_HgssNewBarkTown' if town else 'gTileset_WesternInteriors',
                   border_filepath=path+'/border.bin',blockdata_filepath=path+'/map.bin',layout_version='emerald')
            m=dict(id=mid(name),name=name,layout=lid,music='MUS_LITTLEROOT',region='REGION_HOENN',
                   region_map_section='MAPSEC_NEW_BARK_TOWN',requires_flash=False,weather='WEATHER_NONE',
                   map_type='MAP_TYPE_TOWN' if town else 'MAP_TYPE_INDOOR',allow_cycling=town,
                   allow_escaping=False,allow_running=True,show_map_name=town,battle_scene='MAP_BATTLE_SCENE_NORMAL',
                   connections=[dict(map='MAP_JOHTO_ROUTE29',offset=0,direction='left')] if town else None,
                   object_events=s['objects'],warp_events=s['warps'],coord_events=[],bg_events=s['signs'])
            if town:
                # Keep the established field music, presentation and encounter settings.
                town_header=json.loads((ROOT/'crossroads/hgss/contracts/new-bark-header.json').read_text())
                m.update(town_header)
                data=[z if isinstance(z,int) else z[2]|ids[z[:2]] for z in s['cells']]
                borders=[0x4c6]*4
            else:
                data=[(0x3000 if (i%w,i//w) in s['walk'] else 0x400)|ids[z] for i,z in enumerate(s['cells'])]
                borders=[0x400|ids[8,0]]*4
            scripts=f'{name}_MapScripts::\n    .byte 0\n'
            for label,dialogue in s['lines'].items():
                msg='SIGN' if label in {e['script'] for e in s['signs']} else 'NPC'
                scripts+=f'\n{label}::\n    msgbox {label}_Text, MSGBOX_{msg}\n    end\n{label}_Text:\n    .string "{dialogue}$"\n'
            write(l['blockdata_filepath'],pack(data));write(l['border_filepath'],pack(borders))
            if not town:
                write('data/maps/'+name+'/map.json',json.dumps(m,indent=2)+'\n')
            write('data/maps/'+name+'/scripts.inc',scripts)
            out[name]=m,l,data
    register(write,sets)
    return out


def install(staged,maps,sizes,tiles,layouts,bylayout,write):
    for n,(m,l,values) in staged.items():
        if l['id'] not in bylayout:
            layouts.append(l);bylayout[l['id']]=l
        else:
            bylayout[l['id']].update(l)
        maps[n]=m;tiles[n]=values;sizes[n]=(l['width'],l['height'])
    if staged:
        # The previous route used a centered three-cell path. At native HGSS
        # route width its seven grass lanes match the town at zero offset.
        offset=0 if sizes['JohtoRoute29']==(96,32) else 1
        maps[TOWN]['connections'][0]['offset']=offset
        back=next(e for e in maps['JohtoRoute29']['connections'] if e['map']==mid(TOWN))
        back['offset']=-offset
        write('data/maps/'+TOWN+'/map.json',json.dumps(maps[TOWN],indent=2)+'\n')
