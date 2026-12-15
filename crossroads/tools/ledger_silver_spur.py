"""Original eastern survey spur and Silver Cavern for Black Ledger."""

import textwrap

from johto_original_maps import actor, new_header, register_layout, stair_pair
from ledger_mountain_tiles import SYMBOL

RIDGE = 'LedgerSilverRidge'
FIRST = 'LedgerSilverCave_1F'
SECOND = 'LedgerSilverCave_2F'
NEW = ((RIDGE, 'JohtoRoute45'), (FIRST, RIDGE), (SECOND, FIRST))
RIDGE_OFFSET = 25


def public_notice(x, y, script):
    return dict(type='sign', x=x, y=y, elevation=0,
                player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script=script)


def script_text(name, lines):
    script = f'{name}_MapScripts::\n    .byte 0\n'
    for key, message, kind in lines:
        text=''
        for i,line in enumerate(textwrap.wrap(message,30)):
            text+=('\\p' if i and i%2==0 else '\\n' if i else '')+line
        script+=f'\n{key}::\n    msgbox {key}_Text, MSGBOX_{kind}\n    end\n{key}_Text:\n    .string "{text}$"\n'
    return script


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    from build_johto_mountains import (Terrain, floor, barrier,
                                      NATIVE_MEADOW, NATIVE_TRACK,
                                      NATIVE_SIGN, NATIVE_TREE, NATIVE_WATER)
    east = maps['JohtoRoute45']
    route = Terrain(sizes['JohtoRoute45'], NATIVE_TREE)
    route.data = tiles['JohtoRoute45']
    # Seven columns on each side of the scrolling connection contain only
    # shared General tiles. The apron is part of the existing two-way grade.
    route.rect(21,34,7,9,NATIVE_TREE)
    route.rect(17,37,11,3,NATIVE_TRACK)
    route.rect(22,36,4,1,NATIVE_MEADOW)
    route.rect(22,40,4,1,NATIVE_MEADOW)
    route.put(22,36,NATIVE_SIGN)
    east['bg_events'].append(public_notice(22,36,'LedgerSilver_Directions'))
    say('LedgerSilver_Directions','SILVER RIDGE. Take the east spur for the signed trail and cave overlook.','SIGN')
    header = new_header(RIDGE,'MAPSEC_JOHTO_ROUTE_45','MUS_ROUTE119',outdoor=True)
    header.update(show_map_name=False,allow_cycling=False)
    east['connections'].append(dict(direction='right',map=header['id'],offset=RIDGE_OFFSET))
    header['connections']=[dict(direction='left',map=east['id'],offset=-RIDGE_OFFSET)]
    ridge=Terrain((32,28),barrier('cliff'))
    ridge.rect(5,3,24,22,floor('heath'))
    ridge.rect(2,7,9,12,floor('meadow'))
    ridge.rect(8,5,13,17,floor('meadow'))
    ridge.rect(12,6,8,9,NATIVE_WATER)
    ridge.rect(15,4,4,2,NATIVE_WATER)
    ridge.stroke([(5,12),(9,12),(9,17),(20,17),(20,11),(24,11),(24,8)],floor('track'),3)
    ridge.stroke([(6,12),(6,9),(10,9)],floor('track'),2)
    ridge.rect(8,7,3,3,floor('meadow'))
    ridge.rect(17,20,8,3,floor('grass'))
    ridge.rect(22,5,6,3,barrier('crest'))
    ridge.put(25,7,floor('portal'))
    for x,y in ((7,18),(9,20),(13,20),(14,5),(21,7),(27,12),(22,22),(27,16),(20,3)):
        ridge.put(x,y,barrier('shrub'))
    for x,y in ((7,5),(9,6),(12,16),(17,19),(22,9),(27,18),(24,24),(27,24)):
        ridge.put(x,y,barrier('stones'))
    ridge.rect(0,0,7,28,NATIVE_TREE)
    ridge.rect(0,12,7,3,NATIVE_TRACK)
    ridge.rect(2,11,4,1,NATIVE_MEADOW)
    ridge.rect(2,15,4,1,NATIVE_MEADOW)
    ridge.put(4,15,NATIVE_SIGN)
    ridge.put(22,10,barrier('trail_marker'))
    header['object_events']=[actor(23,13,'HIKER','LedgerSilver_Surveyor','LEFT')]
    header['bg_events']=[public_notice(4,15,'LedgerSilver_RidgeMarker'), public_notice(22,10,'LedgerSilver_CaveMarker')]

    first_header=new_header(FIRST,'MAPSEC_JOHTO_ROUTE_45','MUS_PETALBURG_WOODS')
    first_header['map_type']='MAP_TYPE_UNDERGROUND'
    lower=Terrain((30,24),barrier('depth'))
    for x,y,w,h in ((3,5,8,7),(5,13,12,10),(13,5,13,8),(20,2,7,5),(16,12,11,8)):
        lower.rect(x,y,w,h,floor('floor'))
    for trace in ([(8,10),(8,15)],[(10,8),(17,8),(17,15)],[(21,7),(23,7),(23,3)]):
        lower.stroke(trace,floor('gravel'),2)
    lower.rect(11,13,6,6,NATIVE_WATER)
    lower.rect(13,11,4,2,NATIVE_WATER)
    lower.rect(19,6,3,3,NATIVE_WATER)
    lower.rect(21,15,5,4,NATIVE_WATER)
    for x,y in ((5,9),(8,7),(14,6),(22,10),(18,13),(9,16),(13,20),(25,6)):
        lower.put(x,y,barrier('calcium'))
    lower.rect(7,19,3,4,floor('gravel'))
    lower.put(8,22,floor('exit'))
    lower.put(23,5,floor('ladder'))
    lower.put(16,6,barrier('plaque'))
    first_header['object_events']=[actor(8,9,'EXPERT_M','LedgerSilver_LowerGuide','DOWN')]
    first_header['bg_events']=[public_notice(16,6,'LedgerSilver_LowerSign')]
    stair_pair(header,(25,7),first_header,(8,22))

    summit_header=new_header(SECOND,'MAPSEC_JOHTO_ROUTE_45','MUS_PETALBURG_WOODS')
    summit_header['map_type']='MAP_TYPE_UNDERGROUND'
    summit=Terrain((26,20),barrier('depth'))
    for x,y,w,h in ((3,10,10,7),(8,6,10,7),(16,3,8,10),(4,15,6,4)):
        summit.rect(x,y,w,h,floor('warm_floor'))
    for trace in ([(6,17),(6,13),(12,13),(12,8),(18,8),(18,4)],[(16,10),(21,10)]):
        summit.stroke(trace,floor('warm_gravel'),2)
    summit.rect(5,10,4,3,NATIVE_WATER)
    summit.rect(14,6,3,2,NATIVE_WATER)
    for x,y in ((3,12),(8,14),(12,7),(4,16),(17,8),(22,11)):
        summit.put(x,y,barrier('calcium'))
    for x,y in ((18,3),(23,6),(16,4)):
        summit.put(x,y,barrier('alcove'))
    summit.rect(19,6,3,2,floor('rug'))
    summit.put(19,5,barrier('bench'))
    summit.put(21,3,barrier('window'))
    summit.put(21,5,barrier('plaque'))
    summit.put(6,17,floor('warm_ladder'))
    summit_header['object_events']=[actor(21,9,'WOMAN_3','LedgerSilver_UpperGuide','LEFT')]
    summit_header['bg_events']=[public_notice(21,5,'LedgerSilver_UpperSign')]
    stair_pair(first_header,(23,5),summit_header,(6,17))

    for h,t in ((header,ridge),(first_header,lower),(summit_header,summit)):
        n=h['name']
        border=barrier('depth') if not h['connections'] else barrier('cliff')
        if not h['connections']:
            air={(i%t.width,i//t.width) for i,v in enumerate(t.data) if not v&0xc00}
            for i,value in enumerate(t.data):
                if value!=barrier('depth'):
                    continue
                x,y=i%t.width,i//t.width
                if any((x+dx,y+dy) in air for dx in (-1,0,1) for dy in (-1,0,1)):
                    t.data[i]=barrier('wall' if n==FIRST else 'warm_wall')
        register_layout(h,layouts,by_layout,t.width,t.height,'gTileset_General',f'gTileset_{SYMBOL}',write,border)
        maps[n]=h
        sizes[n]=(t.width,t.height)
        tiles[n]=t.data

    return {
        RIDGE:script_text(RIDGE,(
            ('LedgerSilver_Surveyor','We keep the east spur marked. The ridge shelter inside the cave is the last stop before the summit.','NPC'),
            ('LedgerSilver_RidgeMarker','SILVER RIDGE. The west path leads to Route 45. The upper path reaches Silver Cavern.','SIGN'),
            ('LedgerSilver_CaveMarker','SILVER CAVERN. Past the lower pool, take the ladder to the outlook.','SIGN'))),
        FIRST:script_text(FIRST,(
            ('LedgerSilver_LowerGuide','Follow the gravel round the pools. The upper ladder is beside the pale rock seam.','NPC'),
            ('LedgerSilver_LowerSign','LOWER GALLERY. The south stair returns to the ridge.','SIGN'))),
        SECOND:script_text(SECOND,(
            ('LedgerSilver_UpperGuide','When the clouds lift, you can see both ridgelines from the window.','NPC'),
            ('LedgerSilver_UpperSign','UPPER OUTLOOK. The ladder on the right climbs to the snow line.','SIGN'))),
    }
