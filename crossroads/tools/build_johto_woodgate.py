"""The east Ilex walking lodge connects Azalea Garden to the spring trail."""
from build_johto_forest import (
    AZALEA, FOREST, Scene, PAVING, ROOM_FLOOR, actor, building, connect_room,
    new_room, portal, publish_room, sign,
)

LODGE = 'IlexForest_EastGate'
OWNED = (LODGE,)
NEW = ((LODGE, FOREST),)


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    # Join the two firebreaks without moving the existing three-lane road.
    # Both entrances are outside the neighbor map's streamed strip.
    gate, floor = new_room(LODGE, 'MAP_ILEX_FOREST_EAST_GATE', 'MAPSEC_ILEX_FOREST', 16, 12)
    for x in (3, 6, 9, 12):
        floor.set(x, 1, 0x060E if x in (3,12) else 0x060F)
    floor.rows(2, 2, [[0x0781,0x0782,0x0694]])
    floor.rows(11, 2, [[0x0694,0x0781,0x0782]])
    floor.rows(5, 5, [[0x07D6, 0x07F6, 0x07F6, 0x07F6, 0x07F6, 0x07D7]])
    floor.rows(7, 8, [[0x0683, 0x0684], [0x068B, 0x068C]])
    floor.set(1, 9, 0x0694)
    floor.set(14, 9, 0x0694)
    gate['object_events'] = [
        actor(7, 4, 'Woodgate_Warden', 'POLICEMAN'),
        actor(9, 8, 'Woodgate_Forester', 'MAN_4', 'LEFT'),
    ]
    say('Woodgate_Warden', 'The left mat leads to ILEX FOREST. The right mat leads to AZALEA GARDEN.')
    say('Woodgate_Forester', 'I leave the wet logs here to dry. The kiln crew takes them down the road at dawn.')
    sign(floor, gate, 2, 7, 'Woodgate_Trail',
         'FOREST EXIT. Follow the spring trail north to the ranch road.', say, 0x0685)
    sign(floor, gate, 13, 7, 'Woodgate_Town',
         'TOWN EXIT. The clinic is north of the garden. The kiln is south of the main road.', say, 0x0685)
    for town, x, y, mat in ((FOREST, 27, 21, 3), (AZALEA, 10, 17, 11)):
        outer = Scene(*sizes[town], 0)
        outer.cells = tiles[town]
        door = building(outer, x, y, 0x3DF, 3, 3, 1)
        outer.rect(x, y+3, 3, 1, PAVING)
        floor.rect(mat, 8, 2, 3, 0x339D)
        connect_room(maps[town], outer, *door, gate, floor, mat, 11)
        floor.set(mat+1, 11, 0x0209)
        gate['warp_events'].append(portal(mat+1, 11, maps[town]['id'], len(maps[town]['warp_events'])-1))
    publish_room(LODGE, floor, gate, maps, sizes, tiles, layouts, by_layout, write)
    return {LODGE: f'{LODGE}_MapScripts::\n    .byte 0\n'}
