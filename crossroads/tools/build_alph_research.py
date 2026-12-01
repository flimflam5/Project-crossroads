"""Project the public HGSS Ruins Research Center using its specific H&S laboratory art."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json

from hgss_room_projection import project
from prepare_hns_ruins_pockets import convert, words, pack
from build_route30_rooms import register_tilesets

ROOT = Path(__file__).resolve().parents[2]
NAME = 'RuinsOfAlph_ResearchCenter'
HEADER = 'MAP_RUINS_OF_ALPH_RESEARCH_CENTER'
SOURCE = ROOT / 'crossroads/donor/hns-ruins-research'
FOLDER = 'data/tilesets/primary/alph_research_lab'


def stage(write):
    facts = json.loads((ROOT / 'crossroads/hgss/canonical_events/ruins-research-geometry.json').read_text())
    ref = facts[HEADER]
    event_bytes=(SOURCE/'292_D24R0102.json').read_bytes()
    assert hashlib.sha1(f'blob {len(event_bytes)}\0'.encode() + event_bytes).hexdigest() == ref['source']['events_blob_sha']
    events=json.loads(event_bytes)
    width, height = 13, 14
    floor = project(HEADER, bounds=(width, height), facts=facts)['walkable']
    donor = 'RuinsOfAlph_Lab_hns'
    dw = words(SOURCE / 'data/layouts' / donor / 'map.bin')
    assert len(dw) == 90
    manifest = json.loads((SOURCE / 'source-sha256.json').read_text())
    for rel, digest in manifest['inputs'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    group = dict(source=donor, primary='johto_building_hns', secondary='house_lab_hns',
                 width=10, height=9, crops={NAME: (0, 0, 10, 9)})
    with TemporaryDirectory(prefix='alph-research-') as tmp:
        td = Path(tmp)
        convert(group, td, source=SOURCE,
                         primary_root=ROOT/'crossroads/donor/hns-charcoal-kiln/data/tilesets/primary',
                         secondary_root=ROOT/'crossroads/donor/hns-route30-rooms/data/tilesets/secondary')
        used = sorted({v & 1023 for v in dw})
        indices = {old: i for i, old in enumerate(used)}
        attrs = [0x1000 | (0x65 if old == 665 else 0) for old in used]
        write(FOLDER + '/metatiles.bin', (td/'metatiles.bin').read_bytes())
        write(FOLDER + '/metatile_attributes.bin', pack(attrs))
        write(FOLDER + '/tiles.png', (td/'tiles.png').read_bytes())
        for i in range(16):
            src = td / 'palettes' / f'{i:02}.pal'
            write(FOLDER+f'/palettes/{i:02}.pal', (src if src.exists() else td/'palettes/00.pal').read_bytes())
    register_tilesets(write, [('AlphResearchLab', FOLDER)], marker='ALPH RESEARCH CENTER')

    # The donor's 10x9 room has rear shelves, two workstations and a sample
    # table. Rebuild those objects at the source's 13x14 public coordinates.
    art = [8] * (width * height)
    def stamp(sx, sy, columns, rows, dx, dy):
        for j in range(rows):
            for i in range(columns):
                art[(dy+j)*width+dx+i] = dw[(sy+j)*10+sx+i] & 1023
    for y in range(3, 13):
        for x in range(1, 12):
            art[y*width+x] = 672
    # A continuous wall. The journal and bookcases at (3,3) and (10..11,3)
    # are distinct examine events in HGSS. Leave desk access at (5..6,3).
    for x in range(13):
        stamp(4, 0, 1, 3, x, 1)
    stamp(0, 0, 4, 3, 0, 1)
    stamp(5, 0, 2, 3, 8, 1)
    stamp(5, 0, 2, 3, 10, 1)
    for x in (5, 6):art[3*width+x] = 672
    # Long laboratory benches fill the two blocked islands. Screens face the
    # south aisle; cupboards fill the fronts without obstructing neighboring rows.
    for x in (6, 10):
        stamp(3, 4, 2, 2, x, 6)
        stamp(5, 4, 2, 2, x, 8)
    for x in (1, 11):stamp(0, 6, 1, 2, x, 11)
    stamp(1, 7, 3, 2, 3, 11)
    # Donor floor 8 is the transparent outer margin; 665 is its red threshold.
    assert ref['warps'][0]['x'] == 4 and ref['warps'][0]['z'] == 12
    assert art[12*width+4] == 665
    data = [(0x3000 if (i%width,i//width) in floor else 0x0400) | indices[tile]
            for i, tile in enumerate(art)]
    base = f'data/layouts/{NAME}'
    layout = dict(id='LAYOUT_RUINS_OF_ALPH_RESEARCH_CENTER', name=NAME+'_Layout', width=width, height=height,
                  primary_tileset='gTileset_AlphResearchLab',secondary_tileset='gTileset_WesternInteriors',
                  border_filepath=base+'/border.bin',blockdata_filepath=base+'/map.bin',layout_version='emerald')
    write(layout['border_filepath'],pack([0x400|indices[8]]*4)); write(layout['blockdata_filepath'],pack(data))
    scripts = NAME + '_MapScripts::\n    .byte 0\n'
    messages = {
        'Director': ('A new archaeologist?\\nOh, just a visitor!', 'NPC'),
        'History': ('The ruins are about 1,500 years old.\\pWho built them, and why?', 'NPC'),
        'Patterns': ('The patterns on the walls may be\\nthe key to understanding the ruins.', 'NPC'),
        'Journal': ('RUINS OF ALPH\\nExploration, year 10.', 'SIGN'),
        'Library': ('Academic books line the shelves.\\pMysteries of the Ancients\\nCode-Breaking Guidebook\\lWeathering Ruins', 'SIGN'),
        'ExteriorSign': ('RUINS RESEARCH CENTER', 'SIGN'),
    }
    for label,(line,kind) in messages.items():
        base_label = NAME+'_'+label
        scripts += (f'\n{base_label}::\n    msgbox {base_label}_Text, MSGBOX_{kind}\n    end\n'
                    f'{base_label}_Text:\n    .string "{line}$"\n')
    roles = {'_000': ('Director','GENTLEMAN'), '_001':('History','SCIENTIST_1'), '_002':('Patterns','SCIENTIST_1')}
    object_events=[]
    for event in events['objects']:
        code=event['scriptId'].split(' +')[0][-4:]; label, sprite=roles[code]
        object_events.append(dict(graphics_id='OBJ_EVENT_GFX_'+sprite, x=event['x'], y=event['z'], elevation=3,
            movement_type='MOVEMENT_TYPE_FACE_'+('UP','DOWN','LEFT','RIGHT')[event['facingDirection']],
            movement_range_x=0,movement_range_y=0,trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
            script=NAME+'_'+label,flag='0'))
    signs=[dict(type='sign',x=e['x'],y=e['z'],elevation=0,player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',
                script=NAME+('_Journal' if '_003' in e['scriptId'] else '_Library')) for e in events['bgs']]
    m=dict(id=HEADER,name=NAME,layout=layout['id'],music='MUS_PETALBURG_WOODS',region='REGION_HOENN',
           region_map_section='MAPSEC_RUINS_OF_ALPH',requires_flash=False,weather='WEATHER_NONE',map_type='MAP_TYPE_INDOOR',
           allow_cycling=False,allow_escaping=False,allow_running=True,show_map_name=False,battle_scene='MAP_BATTLE_SCENE_NORMAL',
           connections=None,object_events=object_events,warp_events=[dict(x=4,y=12,elevation=0,dest_map='MAP_RUINS_OF_ALPH',dest_warp_id='6')],
           coord_events=[],bg_events=signs)
    assert all((o['x'],o['y']) in floor for o in object_events)
    write(f'data/maps/{NAME}/map.json',json.dumps(m,indent=2)+'\n');write(f'data/maps/{NAME}/scripts.inc',scripts)
    return m,layout,data
