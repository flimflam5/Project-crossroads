"""Rebuild the two existing Tohjo Falls rooms as an original river gallery."""

from build_johto_mountains import Terrain, NATIVE_WATER, barrier, floor
from johto_original_maps import baseline_header, register_layout
from ledger_mountain_tiles import SYMBOL

OWNED = ('TohjoFalls_1F', 'TohjoFalls_2F')
NEW = ()
WATERFALL = 0x10B9


def lower():
    room = Terrain((28, 22), barrier('depth'))
    room.rect(3, 2, 22, 17, barrier('wall'))
    room.rect(4, 3, 20, 15, floor('gravel'))
    room.rect(6, 5, 17, 11, floor('floor'))
    room.rect(7, 17, 7, 2, floor('gravel'))
    room.rect(8, 19, 5, 1, barrier('base_wall'))
    room.put(10, 19, floor('exit'))
    room.rect(8, 6, 11, 9, NATIVE_WATER)
    room.rect(10, 5, 7, 1, NATIVE_WATER)
    room.rect(10, 13, 9, 3, NATIVE_WATER)
    room.rect(12, 8, 3, 3, WATERFALL)
    room.rect(16, 8, 3, 2, barrier('base_wall'))
    room.rect(12, 7, 6, 1, barrier('wall'))
    room.rect(20, 4, 2, 12, floor('gravel'))
    room.put(22, 4, floor('ladder'))
    for point in ((4, 4), (6, 13), (9, 16), (19, 16), (23, 14), (23, 5)):
        room.put(*point, barrier('calcium'))
    return room


def upper():
    room = Terrain((28, 22), barrier('depth'))
    room.rect(3, 2, 22, 17, barrier('warm_wall'))
    room.rect(4, 3, 20, 15, floor('warm_floor'))
    room.rect(6, 5, 10, 3, floor('warm_gravel'))
    room.rect(16, 7, 6, 5, NATIVE_WATER)
    room.rect(15, 9, 3, 4, NATIVE_WATER)
    room.rect(7, 9, 6, 3, barrier('warm_base_wall'))
    room.rect(14, 12, 3, 2, barrier('alcove'))
    room.rect(6, 14, 13, 1, floor('warm_gravel'))
    room.put(5, 16, floor('warm_ladder'))
    room.rect(13, 3, 4, 1, barrier('bench'))
    room.put(17, 3, barrier('plaque'))
    room.put(23, 5, barrier('plaque'))
    return room


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    for name, scene, contact, sign_positions in (
        (OWNED[0], lower(), (5, 6), ((20, 6),)),
        (OWNED[1], upper(), (10, 4), ((17, 3), (23, 5))),
    ):
        header = baseline_header(name)
        header['layout'] = 'LAYOUT_LEDGER_TOHJO_' + name.rsplit('_', 1)[1]
        header['object_events'][0].update(x=contact[0], y=contact[1])
        for note, location in zip(header['bg_events'], sign_positions, strict=True):
            note.update(x=location[0], y=location[1])
            scene.put(*location, barrier('plaque'))
        maps[name], sizes[name], tiles[name] = header, (scene.width, scene.height), scene.data
        register_layout(header, layouts, by_layout, scene.width, scene.height,
                        'gTileset_General', 'gTileset_' + SYMBOL, write, barrier('depth'))
    return {}
