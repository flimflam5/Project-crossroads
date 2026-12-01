"""Project the three Cherrygrove homes onto their original room footprints."""
import hashlib
import json
from pathlib import Path

from build_route30_rooms import pack_room_tiles, projected_art, register_tilesets
from hgss_room_projection import project
from prepare_hns_ruins_pockets import pack, words

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'crossroads/donor/hns-cherrygrove-houses'
PLANS = (
    ('SouthwestHouse', 'SOUTHWEST_HOUSE', 'MAN_1 LITTLE_BOY',
     ('The sea is close enough to hear\\nfrom our house.', 'I watch the waves by the shore.')),
    ('GuideGentHouse', 'GUIDE_GENT_HOUSE', 'OLD_MAN',
     ('The road north leads to ROUTE 30.\\pYou can reach NEW BARK TOWN\\nby taking ROUTE 29 to the east.',)),
    ('SoutheastHouse', 'SOUTHEAST_HOUSE', 'BOY_1 GIRL_1',
     ('We meet here before walking\\nout to ROUTE 29.', 'Sometimes we go down to the sea\\ninstead.')),
)
NAMES = ['CherrygroveCity_' + plan[0] for plan in PLANS]


def append_rooms(plans):
    known = {p['name'] for p in plans}
    for name in NAMES:
        if name not in known:
            plans.append(dict(name=name, parent='CherrygroveCity', cluster='west',
                              kind='hgss', status='runtime-review-pending'))


def stage(write):
    refs = json.loads((ROOT/'crossroads/hgss/canonical_events/cherrygrove-geometry.json').read_text())
    for file, expected in json.loads((SOURCE/'source-sha256.json').read_text())['files'].items():
        assert hashlib.sha256((SOURCE/'data'/file).read_bytes()).hexdigest() == expected, file
    symbols = []
    rooms = {}
    for index, (_, suffix, residents, messages) in enumerate(PLANS):
        name = NAMES[index]
        header = 'MAP_CHERRYGROVE_' + suffix
        shape = project(header, facts=refs)
        ref = refs[header]
        width, height = shape['width'], shape['height']
        assert (width, height) == (11, 10)
        donor = f'CherrygroveCity_House{index+1}_hns'
        original = words(SOURCE/'data/layouts'/donor/'map.bin')
        folder = 'data/tilesets/primary/cherrygrove_' + suffix.lower()
        sym = name.replace('_','')
        ids, attrs, void = pack_room_tiles(write,name,donor,SOURCE,13,10,original,folder,
                                           231 if index == 0 else 327)
        symbols.append((sym,folder))
        art = projected_art(True,original,width,height,donor_width=13,
                            floor=169 if index == 0 else 265,table_left=3 if index == 0 else 4)
        # Every source house has a potted plant at (9,3). Its upper half is
        # rendered against the rear wall, with its base on the occupied cell.
        art[2*width+9] = original[7*13+10] & 1023
        art[3*width+9] = original[8*13+10] & 1023
        floors = shape['walkable']
        grid = []
        for i,tile in enumerate(art):
            x, y = i % width, i // width
            outside = y == 0 or (y >= 4 and x in (0,width-1)) or (y == height-1 and x not in (3,4,5))
            grid.append(0x400|void if outside else (0x3000 if (x,y) in floors else 0x400)|ids.index(tile))
        assert {(i%width,i//width) for i,v in enumerate(grid) if not v & 0xc00} == floors
        door, = ref['warps']
        assert [(i%width,i//width) for i,v in enumerate(grid) if attrs[v&1023]&255 == 0x65] == [(door['x'],door['z'])]
        actors = []
        script = f'{name}_MapScripts::\n    .byte 0\n'
        for i,(graphic,anchor,line) in enumerate(zip(residents.split(),ref['objects'],messages,strict=True)):
            label=f'{name}_Resident{i+1}'
            assert (anchor['x'],anchor['z']) in floors
            actors.append(dict(graphics_id='OBJ_EVENT_GFX_'+graphic,x=anchor['x'],y=anchor['z'],
                               elevation=3,movement_type='MOVEMENT_TYPE_FACE_DOWN',movement_range_x=0,
                               movement_range_y=0,trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
                               script=label,flag='0'))
            script += f'\n{label}::\n    msgbox {label}_Text, MSGBOX_NPC\n    end\n{label}_Text:\n    .string "{line}$"\n'
        base=f'data/layouts/{name}'
        lid='LAYOUT_CHERRYGROVE_CITY_'+suffix
        layout=dict(id=lid,name=name+'_Layout',width=width,height=height,primary_tileset='gTileset_'+sym,
                    secondary_tileset='gTileset_WesternInteriors',border_filepath=base+'/border.bin',
                    blockdata_filepath=base+'/map.bin',layout_version='emerald')
        warp=dict(x=door['x'],y=door['z'],elevation=0,dest_map='MAP_CHERRYGROVE_CITY',dest_warp_id=str(5+index))
        city = json.loads((ROOT/'data/maps/CherrygroveCity/map.json').read_text())
        m=dict(id='MAP_CHERRYGROVE_CITY_'+suffix,name=name,layout=lid,music=city['music'],region=city['region'],
               region_map_section=city['region_map_section'],requires_flash=False,weather='WEATHER_NONE',
               map_type='MAP_TYPE_INDOOR',allow_cycling=False,allow_escaping=False,allow_running=True,
               show_map_name=False,battle_scene='MAP_BATTLE_SCENE_NORMAL',connections=None,object_events=actors,
               warp_events=[warp],coord_events=[],bg_events=[])
        write(layout['blockdata_filepath'],pack(grid))
        write(layout['border_filepath'],pack([0x400|void]*4))
        write(f'data/maps/{name}/map.json',json.dumps(m,indent=2)+'\n')
        write(f'data/maps/{name}/scripts.inc',script)
        rooms[name]=m,layout,grid
    register_tilesets(write,symbols,'CHERRYGROVE HOMES')
    return rooms
