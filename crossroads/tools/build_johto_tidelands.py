"""Cianwood households and the crystal stairs of the west cliff.

These are original layouts made from the installed Black Ledger materials.
Preserve the city's existing anchors, the weather station and both cave paths.
"""
from build_johto_safari import (
    Ground, bookshelf, desk, display, ROOM_FLOOR, ROOM_VOID, ROOM_WALL,
    CAVE_VOID, CAVE_LADDER, CAVE_MOUTH, SIGN, PATH, FLOWERS,
)
from johto_original_maps import actor, layout_name, portal, register_layout, stair_pair

CITY = 'CianwoodCity'
ROUTE = 'JohtoRoute47'
CAMERA = CITY + '_CameraHouse'
HARBOR = CITY + '_HarborHouse'
TOWER = tuple(f'LedgerEmbeddedTower_{i}F' for i in range(1, 4))
CLIFF = 'CliffCave_3F'
OLD_CLIFF = 'CliffCave_1F'
NEW = ((CAMERA, CITY), (HARBOR, CITY), *((n, ROUTE) for n in TOWER), (CLIFF, ROUTE))
OWNED = tuple(name for name, _ in NEW)

# Black Ledger uses the local 4-cell house modules. Only the visible door
# accepts an approach. The two wider exit mats inside each home both work.
HOUSE = (
    (0x06C0, 0x06C1, 0x06C1, 0x06C2),
    (0x06C8, 0x06C9, 0x06C9, 0x06CA),
    (0x06D0, 0x06D4, 0x06D1, 0x06D2),
    (0x0420, 0x02DC, 0x0413, 0x0422),
)
SITES = (
    (CAMERA, 17, 8, 'Tidelands_CameraSign', 'NORTH LIGHT STUDIO. Portraits and coastal prints.'),
    (HARBOR, 33, 30, 'Tidelands_HarborSign', 'HARBOR HOUSE. A quiet home for little travelers.'),
)
ROOFS = ((8, 5), (24, 34), (28, 13), (8, 28))
PHOTO = r'''
Tidelands_Photographer::
    lock
    faceplayer
    msgbox Tidelands_Prompt, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Tidelands_Decline
    closemessage
    delay 28
    playse SE_CLICK
    fadescreen FADE_TO_WHITE
    fadescreen FADE_FROM_WHITE
    msgbox Tidelands_Portrait, MSGBOX_DEFAULT
    release
    end
Tidelands_Decline:
    msgbox Tidelands_Album, MSGBOX_DEFAULT
    release
    end
Tidelands_Prompt:
    .string "I'm testing the flash. Can you\nstand still for a moment?$"
Tidelands_Portrait:
    .string "Perfect! I can see every crease\nin that tie.$"
Tidelands_Album:
    .string "Have a look at the prints in\nthe case by the window.$"
'''


def notice(header, x, y, label, message, say):
    header['bg_events'].append(dict(type='sign', x=x, y=y, elevation=0,
        player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script=label))
    if message:
        say(label, message, 'SIGN')


def surface(name, sizes, tiles):
    ground = Ground(sizes[name], 0)
    ground.tiles = tiles[name]
    return ground


def city_approach(maps, sizes, tiles, say):
    city = maps[CITY]
    ground = surface(CITY, sizes, tiles)
    # Joe could stand in these roof cells and lose almost his whole sprite.
    # Preserve every graphic, attribute and existing entrance byte.
    for left, y in ROOFS:
        for x in range(left, left + 4):
            i = y * ground.width + x
            assert ground.tiles[i] >> 12 == 3
            ground.tiles[i] |= 0x400
    # Complete the paired hedge rows clipped by the Gym's outer edges.
    # The two intact hedge plots stay off the approved stamp and the road.
    ground.set(8, 11, 0x3001)
    for x, y in ((6,11), (16,12), (33,33)):
        ground.stamp(x, y, ((0x04C6, 0x04C7), (0x04C6, 0x04C7)))
    ground.rectangle(13, 9, 7, 2, PATH)
    ground.rectangle(28, 31, 8, 2, PATH)
    ground.rectangle(30, 32, 2, 4, PATH)
    for x, y in ((13, 6), (14, 6), (14, 7), (21, 6), (21, 7),
                 (30, 27), (30, 28), (37, 29), (37, 30)):
        ground.set(x, y, FLOWERS)
    for name, x, y, label, sign in SITES:
        if name == CAMERA:
            # One extra print window and a striped shade on the studio.
            ground.stamp(x - 1, y - 3, (
                (0x06C0, 0x06C1, 0x06C1, 0x06C1, 0x06C2),
                (0x06C8, 0x06C9, 0x06C9, 0x06C9, 0x06CA),
                (0x06D0, 0x06D4, 0x06D3, 0x06D3, 0x06D2),
                (0x0420, 0x02DC, 0x0413, 0x0413, 0x0422),
            ))
        else:
            ground.stamp(x - 1, y - 3, HOUSE)
        ground.set(x - 1, y + 2, SIGN)
        notice(city, x - 1, y + 2, label, sign, say)
        home = maps[name]
        n = len(city['warp_events'])
        city['warp_events'].append(portal(x, y, home['id'], 0))
        for door in (6, 7):
            home['warp_events'].append(portal(door, 11, city['id'], n))


def tower_approach(maps, sizes, tiles, say):
    shore = maps[ROUTE]
    ground = surface(ROUTE, sizes, tiles)
    # Two independent side trails off the existing wide road. The tower
    # mouth is in the west bluff beside the weather station, never on it.
    ground.rectangle(16, 10, 2, 6, PATH)
    ground.rectangle(32, 11, 3, 2, PATH)
    for x, y in ((12, 10), (13, 10), (18, 11), (18, 12), (35, 11), (36, 11)):
        ground.set(x, y, FLOWERS)
    assert len(shore['warp_events']) == 4
    for name, x, y, script, label in (
        (TOWER[0], 16, 9, 'Tidelands_TowerSign', 'EMBEDDED TOWER. Listen for the sound of the crystal stairs.'),
        (CLIFF, 33, 10, 'Tidelands_CliffSign', 'CLIFF CAVE. High gallery. A ladder joins the western chamber.'),
    ):
        ground.set(x, y - 1, 0x049F)
        ground.set(x, y, CAVE_MOUTH)
        ground.set(x - 1, y + 1, SIGN)
        notice(shore, x - 1, y + 1, script, label, say)
        shore['warp_events'].append(portal(x, y, 'MAP_' + layout_name(name), 0))
    old = maps[OLD_CLIFF]
    assert len(old['warp_events']) == 2
    old['warp_events'].append(portal(5, 4, 'MAP_CLIFF_CAVE_3_F', 1))
    surface(OLD_CLIFF, sizes, tiles).set(5, 4, CAVE_LADDER)


def home(name, header, say):
    g = Ground((14, 12), ROOM_VOID)
    g.rectangle(1, 1, 12, 2, ROOM_WALL)
    g.rectangle(1, 3, 12, 8, ROOM_FLOOR)
    g.stamp(6, 11, ((0x0208, 0x0209),))
    g.set(1, 9, 0x0622)
    g.set(12, 9, 0x0622)
    if name == CAMERA:
        # The sitting rug, print cabinet, album shelves and printing desk.
        g.rectangle(5, 4, 4, 4, 0x3221)
        display(g, 2, 1)
        bookshelf(g, 10, 1)
        g.stamp(6, 2, ((0x0741, 0x0742),))
        desk(g, 10, 7)
        g.stamp(2, 6, ((0x0744, 0x0745),))
        header['object_events'] = [actor(7, 5, 'GENTLEMAN', 'Tidelands_Photographer')]
        for x in (2, 3):
            notice(header, x, 2, 'Tidelands_Prints', None, say)
        say('Tidelands_Prints', 'One print shows a fishing boat with a whole family of sleepy birds on its roof.', 'SIGN')
        notice(header, 10, 8, 'Tidelands_Desk', 'A wet print is pinned by its corners. A lighthouse appears in the mist.', say)
        return g, PHOTO
    # Warm shelter with two small beds, a basket nook and a feeding table.
    g.rectangle(2, 5, 4, 3, 0x3221)
    g.stamp(1, 3, ((0x065A, 0x065B), (0x065C, 0x065D)))
    g.stamp(4, 3, ((0x065A, 0x065B), (0x065C, 0x065D)))
    bookshelf(g, 9, 1)
    desk(g, 8, 6)
    g.stamp(11, 5, ((0x0744, 0x0745),))
    g.stamp(3, 9, ((0x0744, 0x0745),))
    header['object_events'] = [actor(6, 6, 'MAN_3', 'Tidelands_Host'),
                               actor(11, 8, 'WOMAN_1', 'Tidelands_Visitor')]
    say('Tidelands_Host', 'My last guest slept in a shoe. I put out two beds and it picked a shoe!')
    say('Tidelands_Visitor', 'He keeps a lamp on in the hall for the little ones afraid of thunder.')
    notice(header, 8, 7, 'Tidelands_Feeding', 'Two tin bowls. One has tiny teeth marks around the rim.', say)
    notice(header, 9, 2, 'Tidelands_Book', 'The guest book is full of paw prints in different colors.', say)
    return g, ''


# Each span gives consecutive rows with inclusive left and right limits.
# The outer two rows/corners are solid rock, including the south exit rim.
PROFILES = {
    TOWER[0]: ((3, 4, 6, 16), (5, 7, 3, 19), (8, 12, 2, 20),
               (13, 14, 4, 18), (15, 16, 8, 14), (17, 17, 11, 11)),
    TOWER[1]: ((3, 5, 4, 18), (6, 10, 2, 20), (11, 13, 3, 19), (14, 16, 6, 16)),
    TOWER[2]: ((3, 4, 8, 14), (5, 6, 5, 17), (7, 12, 3, 19),
               (13, 14, 5, 17), (15, 16, 8, 14)),
    CLIFF: ((3, 5, 3, 10), (6, 9, 2, 19), (10, 12, 10, 20),
            (13, 14, 5, 18), (15, 16, 6, 10), (17, 17, 8, 8)),
}


def cave(name, header, say):
    g = Ground((23, 20), CAVE_VOID)
    for start, end, left, right in PROFILES[name]:
        g.rectangle(left, start, right - left + 1, end - start + 1, 0x3333)
    floor = {(i % g.width, i // g.width) for i, word in enumerate(g.tiles) if word == 0x3333}
    for y in range(1, g.height - 1):
        for x in range(1, g.width - 1):
            if (x, y) in floor:
                continue
            if any((x + dx, y + dy) in floor for dx, dy in (
                    (1, 0), (-1, 0), (0, 1), (0, -1))):
                g.set(x, y, 0x072D)
    for event in header['warp_events']:
        x, y = event['x'], event['y']
        assert (x, y) in floor
        if y == 17:
            g.set(x, y, 0x333B)
            g.set(x, y + 1, 0x060C)
        else:
            g.set(x, y, 0x333D)
    script = ''
    if name == CLIFF:
        g.rectangle(10, 8, 6, 2, 0x1170)
        g.rectangle(15, 10, 3, 2, 0x1170)
        for x, y in ((4, 3), (7, 6), (18, 7), (16, 13), (11, 11), (6, 14)):
            g.set(x, y, 0x0728)
        header['object_events'].append(actor(12, 7, 'HIKER', 'Tidelands_Hiker'))
        say('Tidelands_Hiker', 'The west ladder leads to the other caves. The sea looks very close from this ledge.')
        g.set(10, 14, SIGN)
        notice(header, 10, 14, 'Tidelands_High', 'CLIFF CAVE. West to the ladder. South to the high trail.', say)
        return g, script
    if name == TOWER[0]:
        for x in (6, 14):
            g.rectangle(x, 7, 3, 5, 0x1170)
        g.rectangle(9, 9, 5, 1, 0x3321)
        for x, y in ((6, 6), (8, 6), (14, 6), (16, 6), (6, 12), (16, 12)):
            g.set(x, y, 0x071F)
        header['object_events'].append(actor(12, 13, 'SCIENTIST_1', 'Tidelands_Surveyor'))
        say('Tidelands_Surveyor', 'Salt water pools here. The red stones upstairs stay dry even in a storm.')
        notes = ((11, 5, 'C', 0x071F, 'A low note rolls between the pools.'),)
    elif name == TOWER[1]:
        for x, y in ((6, 6), (14, 6), (6, 11), (14, 11)):
            g.rectangle(x, y, 3, 2, 0x0728)
            g.set(x + 1, y, 0x0727)
        for x in (10, 12):
            g.rectangle(x, 6, 1, 7, 0x3321)
        notes = ((11, 9, 'E', 0x0727, 'The red stone answers with a clear middle note.'),)
    else:
        for i in range(5):
            for x in (7 + i, 15 - i):
                g.set(x, 9 - i, 0x3321)
                g.set(x, 9 + i, 0x3321)
        for x, y in ((6, 7), (16, 7), (6, 11), (16, 11)):
            g.set(x, y, 0x0728)
        notes = ((8, 9, 'C', 0x071F, 'The blue stone echoes the pool below.'),
                 (11, 6, 'G', 0x0728, 'The sharpest note rings from the ceiling.'),
                 (14, 9, 'E', 0x0727, 'The red stone sings back to you.'))
        g.set(11, 11, SIGN)
        notice(header, 11, 11, 'Tidelands_Chord', 'TONE CHAMBER. Touch the blue, red and pale stones to hear the tower sing.', say)
    for x, y, pitch, tile, message in notes:
        g.set(x, y, tile)
        label = f'Tidelands_Tone{TOWER.index(name)}{pitch}'
        notice(header, x, y, label, None, say)
        script += f'\n{label}::\n    playse SE_NOTE_{pitch}\n    goto {label}_Read\n'
        say(label + '_Read', message, 'SIGN')
    return g, script


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    city_approach(maps, sizes, tiles, say)
    tower_approach(maps, sizes, tiles, say)
    first, second, crown = [maps[n] for n in TOWER]
    first['warp_events'].append(portal(11, 17, maps[ROUTE]['id'], 4))
    stair_pair(first, (18, 6), second, (5, 4))
    stair_pair(second, (17, 9), crown, (11, 15))
    maps[CLIFF]['warp_events'].extend((portal(8, 17, maps[ROUTE]['id'], 5),
                                       portal(5, 5, maps[OLD_CLIFF]['id'], 2)))
    scripts = {}
    for name in OWNED:
        header = maps[name]
        if name in (CAMERA, HARBOR):
            header['music'] = 'MUS_LITTLEROOT'
            primary, secondary, border = 'gTileset_Building', 'gTileset_WesternInteriors', ROOM_VOID
            ground, interaction = home(name, header, say)
        else:
            header.update(map_type='MAP_TYPE_UNDERGROUND', music='MUS_CAVE_OF_ORIGIN')
            primary, secondary, border = 'gTileset_General', 'gTileset_Cave', CAVE_VOID
            ground, interaction = cave(name, header, say)
        sizes[name] = ground.width, ground.height
        tiles[name] = ground.tiles
        register_layout(header, layouts, by_layout, *sizes[name], primary, secondary, write, border)
        scripts[name] = f'{name}_MapScripts::\n    .byte 0\n' + interaction
    return scripts
