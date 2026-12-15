"""Original region work for Black Ledger's eastern mountains."""

import json
import struct
from pathlib import Path

from ledger_mountain_tiles import IDS, SYMBOL, generate
from ledger_silver_spur import NEW as SILVER_NEW, install as install_silver

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'crossroads/johto/mountain-foundation'
ROUTES = ('JohtoRoute44', 'JohtoRoute45', 'JohtoRoute46')
CAVERNS = ('DarkCave_1F', 'DarkCave_2F', 'DarkCave_3F',
           'IcePath_1F', 'IcePath_2F', 'IcePath_3F', 'IcePath_4F',
           'DragonsDen_1F', 'DragonsDen_2F')
HOMES = ('BlackthornCity_Residence', 'BlackthornCity_Workshop')
CORE = ROUTES + CAVERNS + ('BlackthornCity',) + HOMES
NEW = SILVER_NEW
OWNED = CORE + tuple(name for name,_ in NEW)
# Common low-number tiles keep cross-map camera margins legible.
NATIVE_MEADOW = 0x3001
NATIVE_TRACK = 0x3121
NATIVE_WATER = 0x1170
NATIVE_TREE = 0x04C6
NATIVE_SIGN = 0x0403
UPPER_ROUTE46_LAYOUT = 'LAYOUT_LEDGER_ROUTE46_FOOTHILLS'
BLACKTHORN_LAYOUT = 'LAYOUT_LEDGER_BLACKTHORN_GARDENS'

class Terrain:
    def __init__(self, size, background):
        self.width, self.height = size
        self.data = [background] * (self.width * self.height)

    def rect(self, x, y, width, height, paint):
        assert 0 <= x and x + width <= self.width, (x,y,width,height)
        assert 0 <= y and y + height <= self.height, (x,y,width,height)
        for sy in range(y, y+height):
            idx = sy*self.width+x
            self.data[idx:idx+width] = [paint] * width

    def stroke(self, points, paint, width=1):
        for (a,b),(c,d) in zip(points, points[1:]):
            assert a==c or b==d, (a,b,c,d)
            self.rect(min(a,c), min(b,d), abs(a-c)+width, abs(b-d)+width, paint)

    def put(self, x, y, paint):
        self.rect(x,y,1,1,paint)

    def restore(self, baseline, x, y, width, height):
        for sy in range(y, y+height):
            idx = sy*self.width+x
            self.data[idx:idx+width] = baseline[idx:idx+width]


def floor(name):
    return 0x3000 | IDS[name]


def barrier(name):
    return 0x0400 | IDS[name]


def baseline(name):
    data = (ART/(name+'.bin')).read_bytes()
    return struct.unpack(f'<{len(data)//2}H', data)



def route_44(size):
    t = Terrain(size, barrier('cliff'))
    t.rect(2, 4, 44, 20, floor('meadow'))
    t.rect(7, 2, 12, 3, floor('heath'))
    t.rect(29, 3, 13, 3, floor('heath'))
    t.rect(9, 21, 21, 5, floor('heath'))
    # The river divides the valley. Bridge decking has ordinary land physics.
    t.stroke([(20,5),(20,10),(25,10),(25,14),(22,14),(22,25)],NATIVE_WATER,3)
    t.stroke([(0,13),(15,13),(15,12),(28,12),(28,13),(37,13),(37,8)],floor('track'),3)
    t.rect(24,12,4,3,floor('ford'))
    t.stroke([(11,15),(11,20),(19,20)],floor('track'),2)
    t.stroke([(30,15),(30,19),(41,19),(41,15)],floor('track'),2)
    for x,y,w,h in ((8,7,6,4),(12,18,5,3),(32,6,4,4),(38,20,5,2),(28,16,4,3)):
        t.rect(x,y,w,h,floor('grass'))
    for x,y in ((8,9),(12,7),(10,18),(8,21),(30,18),(42,16),(34,22),(45,9),(32,5)):
        t.put(x,y,barrier('shrub'))
    for x,y in ((10,4),(15,5),(40,7),(19,6),(28,21),(29,22),(33,23),(45,17)):
        t.put(x,y,barrier('stones'))
    t.rect(37,5,3,2,barrier('crest'))
    t.put(38,6,floor('portal'))
    t.rect(37,7,3,3,floor('track'))
    t.restore(baseline('JohtoRoute44'),0,0,7,size[1])
    # Mahogany's east connection can draw eight columns of this map.
    # Match its primary path, grass and hedges before either bank switches.
    t.rect(7,0,1,size[1],NATIVE_TREE)
    t.rect(7,2,1,22,NATIVE_MEADOW)
    t.rect(0,13,8,3,0x3129)
    return t


def route_45(size):
    t = Terrain(size, barrier('cliff'))
    t.rect(4, 1, 20, 61, floor('heath'))
    for x,y,width,height in ((2,12,4,10),(21,15,5,13),(2,33,6,11),(20,47,6,10)):
        t.rect(x,y,width,height,barrier('crest'))
    # The terraced trail has a two-way graded road and a separate ledge lane.
    route = [(13,0),(13,5),(19,5),(19,18),(10,18),(10,29),(17,29),(17,40),
             (11,40),(11,50),(16,50),(16,55),(13,55),(13,61)]
    t.stroke(route,floor('track'),3)
    t.rect(19,10,3,2,barrier('crest'))
    t.put(19,12,floor('portal'))
    t.rect(18,13,3,3,floor('track'))
    for x,y,w,h in ((6,8,5,7),(11,21,5,5),(19,32,4,4),(8,46,4,3),(19,56,4,4)):
        t.rect(x,y,w,h,floor('grass'))
    for x,y in ((5,25),(5,26),(8,11),(21,21),(13,38),(9,50),(20,61),(6,52)):
        t.put(x,y,barrier('shrub'))
    for x,y,w,h in ((12,23,10,1),(9,35,6,1),(16,45,9,1),(5,53,7,1)):
        t.rect(x,y,w,h,barrier('crest'))
    for x,y in ((18,23),(12,35),(19,45),(8,53)):
        t.rect(x,y-1,2,3,floor('track'))
        t.rect(x,y,2,1,barrier('jump_south')|0x3000)
    # Existing city and Route 46 scroll joins preserve the same three lanes.
    for start in (0,57):
        t.rect(0,start,28,7,NATIVE_TREE)
        t.rect(13,start,3,7,NATIVE_TRACK)
        t.rect(11,start+1,2,5,NATIVE_MEADOW)
        t.rect(16,start+1,2,5,NATIVE_MEADOW)
    t.rect(12,54,6,4,floor('track'))
    return t


def route_46(size, gate_layout):
    t = Terrain(size,NATIVE_TREE)
    t.rect(3,4,22,29,NATIVE_MEADOW)
    # Reused north-facing mountain trees match the existing Gate Approach set.
    for x,y in ((4,4),(4,14),(20,8),(21,11),(20,15),(21,20),(7,21),(6,25),(7,28)):
        t.rect(x,y,2,3,NATIVE_TREE)
    t.stroke([(13,0),(13,8),(10,8),(10,13),(15,13),(15,25),(13,25),(13,32)],NATIVE_TRACK,3)
    t.rect(6,7,3,2,NATIVE_TRACK)
    t.rect(6,9,6,2,NATIVE_TRACK)
    for x,y in ((6,6),(9,7),(5,17),(9,18),(20,26),(20,28),(17,6)):
        t.put(x,y,0x0471)
    t.put(7,8,0x00a7)
    for x,y,w,h in ((5,11,4,4),(16,9,4,6),(18,25,5,3),(10,16,3,4)):
        t.rect(x,y,w,h,0x300d)
    t.rect(0,0,28,7,NATIVE_TREE)
    t.rect(13,0,3,8,NATIVE_TRACK)
    t.rect(11,1,2,5,NATIVE_MEADOW)
    t.rect(16,1,2,5,NATIVE_MEADOW)
    t.restore(gate_layout,0,33,28,size[1]-33)
    return t


def blackthorn(size):
    t = Terrain(size,NATIVE_TREE)
    t.rect(3,3,42,37,NATIVE_MEADOW)
    t.rect(2,12,44,23,NATIVE_MEADOW)
    # Two town squares linked by a descending street and a north pond terrace.
    paths=(
        [(8,10),(8,14),(18,14),(18,23),(23,23),(23,41)],
        [(9,33),(9,36),(35,36),(35,33)],
        [(9,22),(18,22)],[(25,18),(25,24),(35,24),(35,21)],
        [(29,24),(29,10),(32,10),(32,8)],
    )
    for p in paths:t.stroke(p,NATIVE_TRACK,2)
    t.rect(14,5,9,5,NATIVE_WATER)
    t.rect(16,4,4,7,NATIVE_WATER)
    t.rect(37,6,5,6,NATIVE_WATER)
    t.rect(38,5,3,8,NATIVE_WATER)
    t.rect(12,10,11,3,NATIVE_TRACK)
    t.rect(35,13,8,2,NATIVE_TRACK)
    t.rect(19,24,14,4,NATIVE_TRACK)
    t.rect(13,27,5,4,NATIVE_MEADOW)
    t.rect(3,22,4,5,NATIVE_MEADOW)
    t.rect(41,27,3,5,NATIVE_MEADOW)
    for x,y in ((4,5),(5,13),(11,3),(24,4),(35,4),(41,4),(42,13),(41,21),
                (14,17),(5,28),(18,28),(28,31),(43,35),(41,38),(36,39),(4,37),(17,38)):
        t.rect(x,y,2,2,NATIVE_TREE)
    # These frozen 189325 areas contain the accepted whole façades, including
    # both leaves of the owner's Blackthorn Gym, and the two existing mouths.
    approved = baseline('BlackthornCity')
    for x,y,w,h in ((7,27,7,7),(33,28,6,6),(20,10,10,9),(33,15,6,7),
                    (7,16,6,7),(7,7,3,3),(31,5,3,3)):
        t.restore(approved,x,y,w,h)
    t.rect(0,37,48,7,NATIVE_TREE)
    t.rect(23,37,3,7,NATIVE_TRACK)
    t.rect(19,37,4,4,NATIVE_MEADOW)
    t.rect(26,37,5,4,NATIVE_MEADOW)
    return t


# Chambers, corridors, and visible internal formations are original layouts.
# Open shapes vary by floor while retaining released wall/door coordinates.
# All listed corridors are dry and traverse in both directions.
CAVE_PLAN = {
    'DarkCave_1F': dict(
        chambers=[(2,3,10,7),(7,11,10,9),(15,5,10,8),(17,13,8,5)],
        walks=[[(7,8),(7,14)],[(11,12),(18,12),(18,16)],[(18,7),(22,7),(22,3)]],
        pools=[(13,8,4,3),(18,13,4,3)],
        rocks=[(3,6),(6,4),(10,5),(11,6),(24,9),(8,15),(15,18),(23,15)]),
    'DarkCave_2F': dict(
        chambers=[(2,12,9,7),(8,5,9,8),(14,10,11,9),(18,2,8,7),(12,17,6,3)],
        walks=[[(4,14),(10,14),(10,8)],[(3,5),(9,5)],[(15,11),(20,11),(20,5)],[(13,12),(13,18)]],
        pools=[(17,14,5,4),(19,12,4,3),(11,5,4,3)],
        rocks=[(4,13),(8,12),(6,17),(20,3),(23,7),(9,8),(21,17)]),
    'DarkCave_3F': dict(
        chambers=[(2,3,10,7),(2,12,11,7),(10,9,14,7),(15,16,9,4)],
        walks=[[(5,7),(5,13)],[(11,6),(15,6),(15,11)],[(19,13),(19,18)],[(23,12),(23,4),(24,4)]],
        pools=[(15,10,4,3),(11,14,5,3)],
        rocks=[(4,7),(9,5),(7,12),(8,14),(20,9),(17,18),(22,17)]),
    'IcePath_1F': dict(
        chambers=[(2,3,10,6),(6,9,9,11),(13,7,11,9),(17,2,9,6)],
        walks=[[(5,8),(9,8),(9,11)],[(13,10),(20,10),(20,6)]],
        ice=[(9,12,4,4),(15,9,4,4),(20,7,3,4)],
        rocks=[(7,16),(11,10),(20,3),(23,8)]),
    'IcePath_2F': dict(
        chambers=[(2,3,10,6),(2,11,10,8),(9,8,16,7),(18,2,8,6)],
        walks=[[(7,7),(7,13)],[(10,11),(14,11),(14,5),(20,5)],[(22,12),(22,6)]],
        ice=[(3,12,6,4),(12,9,7,3),(16,12,7,2)],
        rocks=[(3,15),(9,14),(12,11),(21,10),(18,13),(22,4)]),
    'IcePath_3F': dict(
        chambers=[(2,3,8,7),(2,11,12,9),(12,4,14,7),(16,10,7,6)],
        walks=[[(5,8),(5,14)],[(9,13),(17,13),(17,7)]],
        pools=[(13,7,3,3),(18,5,5,3)],
        ice=[(7,12,5,5),(13,11,5,3),(18,10,3,4)],
        rocks=[(4,12),(8,14),(10,17),(15,6),(21,9),(23,5)]),
    'IcePath_4F': dict(
        chambers=[(2,3,9,5),(3,10,10,9),(11,5,14,7),(12,13,10,7)],
        walks=[[(6,6),(6,12)],[(9,12),(16,12),(16,7)],[(20,9),(20,14)]],
        ice=[(12,7,6,4),(15,14,4,4),(7,15,4,3)],
        rocks=[(11,5),(13,10),(18,9),(19,12),(6,13),(16,16),(20,16)]),
    'DragonsDen_1F':dict(
        chambers=[(2,3,9,6),(9,8,16,11),(17,2,9,8),(8,13,5,7)],
        walks=[[(8,6),(13,6),(13,11)],[(20,9),(20,4)],[(10,16),(10,19)]],
        pools=[(13,12,9,4),(15,10,6,2),(15,16,4,3)],
        rocks=[(11,8),(23,10),(9,13),(13,18),(23,17)]),
    'DragonsDen_2F':dict(
        chambers=[(2,3,10,8),(11,5,14,10),(3,11,12,8),(15,14,10,5)],
        walks=[[(7,9),(7,15)],[(12,11),(17,11),(17,15)]],
        pools=[(12,7,4,3),(19,11,4,3)],
        rocks=[(10,6),(10,13),(16,9),(19,16),(23,14)])
}

GUIDES = {
    'DarkCave_1F': ('Water seeps through the limestone here. The ladder to the lower galleries is in the northeast.',
                    'VIOLET ENTRANCE. The pale stones mark the dry shelf around the pool.'),
    'DarkCave_2F': ('The broad way around the pool reaches both ladder shafts. A separate passage opens onto ROUTE 46.',
                    'LOWER GALLERIES. The west ladder returns to the Violet entrance. The northeast ladder leads to the high ridge.'),
    'DarkCave_3F': ('A draft carries seed husks in from the ridge. Follow the gravel south to the open air.',
                    'RIDGE GALLERY. ROUTE 45 is through the south exit.'),
    'IcePath_1F': ('The pale shelves grip your boots. A shiny patch carries you until you hit a clear floor or the far wall.',
                   'ICE PATH WEST. Gravel east of the first pool leads to the next ladder.'),
    'IcePath_2F': ('Try the ice where the gravel meets it. The northern foot ledge is open in both directions.',
                   'MORAINE HALL. The lower path loops around the ice.'),
    'IcePath_3F': ('The meltwater runs beneath this floor. Pebbles mark the route around the frozen banks.',
                   'MELTWATER SHELF. Use the dry ledges to reach the northeast shaft.'),
    'IcePath_4F': ('You can feel air coming in from town. The exit is at the bottom of the dry ramp.',
                   'BLACKTHORN EXIT. Take the southern stair to town.'),
    'DragonsDen_1F': ('People keep the mineral pools clear. The east stair descends to the watch alcove.',
                      'DRAGON\'S DEN. The west bank stays dry all year.'),
    'DragonsDen_2F': ('We record the water level and leave the little lamps burning as markers.',
                      'WATCH ALCOVE. The southwest stair returns to the upper pools.'),
}


def cave(name, size, header):
    plan = CAVE_PLAN[name]
    warm = name.startswith('Dragons')
    ice = name.startswith('IcePath')
    base = 'warm_floor' if warm else 'frost' if ice else 'floor'
    path = 'warm_gravel' if warm else 'gravel'
    wall = 'warm_wall' if warm else 'ice_wall' if ice else 'wall'
    lower_wall = 'warm_base_wall' if warm else 'ice_wall' if ice else 'base_wall'
    t = Terrain(size, barrier('depth'))
    for x,y,w,h in plan['chambers']:
        t.rect(x,y,w,h,floor(base))
    for trace in plan['walks']:
        t.stroke(trace,floor(path),2)
    for x,y,w,h in plan.get('pools', []):
        t.rect(x,y,w,h,NATIVE_WATER)
    for x,y,w,h in plan.get('ice', []):
        t.rect(x,y,w,h,floor('ice'))
    for i,(x,y) in enumerate(plan['rocks']):
        t.put(x,y,barrier('calcium' if i%3 == 0 else 'boulder'))
    # Readable dry apron around every preserved ordinal. Both dry paths and
    # old migration can stand here without landing in an ice movement state.
    for event in header['warp_events']:
        x,y=event['x'],event['y']
        t.rect(x-1,max(2,y-2),3,3,floor(base))
        t.rect(x-1,y+1,3,1,floor(base))
        door = event['dest_map'].startswith(('MAP_JOHTO_ROUTE','MAP_BLACKTHORN_CITY'))
        if door:
            t.rect(x-1,y+1,3,2,barrier(lower_wall))
        t.put(x,y,floor(('warm_' if warm else '') + ('exit' if door else 'ladder')))
    for sign in header['bg_events']:
        x,y=sign['x'],sign['y']
        t.rect(x-2,y+1,3,2,floor(path))
        t.put(x,y,barrier('plaque'))
    for actor in header['object_events']:
        x,y=actor['x'],actor['y']
        t.rect(x,y,4,2,floor(path))
    if warm:
        for x,y in ((3,3),(9,4),(24,5),(24,17),(12,16)):
            t.put(x,y,barrier('alcove'))
        if name.endswith('_2F'):
            t.rect(19,15,3,2,floor('rug'))
            t.put(20,14,barrier('table'))
            t.put(18,15,barrier('bench'))
        else:
            t.put(21,6,barrier('plaque'))
    open_cells = {(i%t.width,i//t.width) for i,v in enumerate(t.data) if not v&0xc00}
    for i, value in enumerate(t.data):
        if value != barrier('depth'):
            continue
        x,y = i%t.width,i//t.width
        if (x,y-1) in open_cells:
            t.data[i] = barrier(lower_wall)
        elif any((x+dx,y+dy) in open_cells for dx in (-1,0,1) for dy in (-2,-1,0,1,2)):
            t.data[i] = barrier(wall)
    return t


def home(name, size, header):
    t = Terrain(size, barrier('warm_wall'))
    t.rect(1,2,12,9,floor('warm_floor'))
    t.rect(2,1,10,1,barrier('warm_base_wall'))
    for x in (3,7,10):
        t.put(x,1,barrier('window'))
    residence = name.endswith('_Residence')
    if residence:
        t.rect(7,3,4,4,floor('rug'))
        t.put(8,4,barrier('table'))
        t.put(7,4,barrier('stool'))
        t.put(9,4,barrier('stool'))
        t.put(3,2,barrier('bench'))
        t.put(2,8,barrier('alcove'))
        t.put(11,9,barrier('crate'))
    else:
        t.rect(2,5,3,1,barrier('bench'))
        t.rect(7,3,4,1,barrier('bench'))
        t.rect(9,8,3,1,barrier('crate'))
        t.put(3,7,barrier('crate'))
        t.put(7,9,barrier('table'))
    t.put(11,2,barrier('plaque'))
    t.put(6,11,floor('warm_exit'))
    for npc in header['object_events']:
        t.put(npc['x'],npc['y'],floor('warm_floor'))
    return t


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(name in maps for name in CORE):
        return {}
    generate(write)
    from build_eight_gym_integration import patch_events
    patch_events('BlackthornCity', maps['BlackthornCity'])
    paintings = {
        'JohtoRoute44': route_44(sizes['JohtoRoute44']),
        'JohtoRoute45': route_45(sizes['JohtoRoute45']),
        'JohtoRoute46': route_46(sizes['JohtoRoute46'], tiles['JohtoRoute46']),
        'BlackthornCity': blackthorn(sizes['BlackthornCity']),
    }
    for name in CAVERNS:
        paintings[name] = cave(name,sizes[name],maps[name])
    for name in HOMES:
        paintings[name] = home(name,sizes[name],maps[name])
    custom = set(CORE) - {'BlackthornCity','JohtoRoute46'}
    for name,t in paintings.items():
        header = maps[name]
        layout = by_layout[header['layout']]
        if name in ('JohtoRoute46','BlackthornCity'):
            # The older gate and Gym generators each own a historical
            # block file. The new live scene leaves those files available.
            new_id, folder = ((UPPER_ROUTE46_LAYOUT,'LedgerRoute46Foothills') if name=='JohtoRoute46'
                              else (BLACKTHORN_LAYOUT,'LedgerBlackthornGardens'))
            layout = dict(layout, id=new_id, name=folder+'_Layout',
                          blockdata_filepath=f'data/layouts/{folder}/map.bin',
                          border_filepath=f'data/layouts/{folder}/border.bin')
            if new_id not in by_layout:
                layouts.append(layout)
                by_layout[new_id] = layout
            else:
                assert layout == by_layout[new_id]
            header['layout'] = new_id
        elif name in custom:
            layout['border_filepath']=f'data/layouts/LedgerMountainBorders/{name}.bin'
        if name in custom:
            layout['primary_tileset']='gTileset_General'
            layout['secondary_tileset']=f'gTileset_{SYMBOL}'
        for event in header['object_events']:
            x,y = event['x'],event['y']
            if t.data[y*t.width+x]&0xFC00 != 0x3000:
                t.put(x,y,NATIVE_MEADOW if name not in custom else floor('warm_floor' if name in HOMES else 'floor'))
        if name in ROUTES or name=='BlackthornCity':
            for event in header['bg_events']:
                t.put(event['x'],event['y'],NATIVE_SIGN)
        tiles[name] = t.data
        # Keep indoor cave shadows distinct from the visible edge tiles.
        border = barrier('cliff') if name in ('JohtoRoute44','JohtoRoute45') else NATIVE_TREE
        if name in CAVERNS:
            border = barrier('depth')
        elif name in HOMES:
            border = barrier('warm_wall')
        if name in custom or name in ('JohtoRoute46','BlackthornCity'):
            write(layout['border_filepath'],struct.pack('<4H',*([border]*4)))
    for name, line in {
        'JohtoRoute44': 'ROUTE 44. West to MAHOGANY. Cross the plank bridge to reach the ICE PATH.',
        'JohtoRoute45': 'ROUTE 45. North to BLACKTHORN. The marked cliff jumps go downhill only. Follow the graded trail uphill.',
        'JohtoRoute46': 'ROUTE 46. South through the gate to ROUTE 29. The low cave mouth leads into DARK CAVE.',
        'BlackthornCity': "BLACKTHORN CITY. ICE PATH and DRAGON'S DEN are north of the civic square. ROUTE 45 is to the south.",
    }.items():
        label = 'Ledger_'+name+'_Directions'
        maps[name]['bg_events'][0]['script'] = label
        say(label,line,'SIGN')
    # Replace only the existing simple guide/text labels from the authored
    # eastern interiors. Existing object IDs, events and services remain.
    scripts = {}
    for name,(guide,note) in GUIDES.items():
        def text(message):
            import textwrap
            lines = textwrap.wrap(message,30)
            return ''.join(('\\p' if i and i%2==0 else '\\n' if i else '')+line
                           for i,line in enumerate(lines))
        m = maps[name]
        g = 'Ledger_'+name+'_Guide'
        s = 'Ledger_'+name+'_Directions'
        m['object_events'][0]['script'] = g
        m['bg_events'][0]['script'] = s
        scripts[name]=f'{name}_MapScripts::\n    .byte 0\n'
        for label,message,kind in ((g,guide,'NPC'),(s,note,'SIGN')):
            scripts[name]+=f'{label}::\n    msgbox {label}_Text, MSGBOX_{kind}\n    end\n'
            scripts[name]+=f'{label}_Text:\n    .string "{text(message)}$"\n'
    scripts.update(install_silver(maps,sizes,tiles,layouts,by_layout,write,say))
    return scripts
