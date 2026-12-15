"""Black Ledger's park interchange, athletic campus and relay practice.

Three retained park roads stay walkable outside. The two staffed passes add
separate pedestrian routes between Goldenrod, Route 35 and National Park.
"""
from PIL import Image, ImageDraw

from build_johto_forest import (
    Scene, GRASS, FLOWERS, PATH, PAVING, TREES, SIGN, building, sign,
    PARK_ROAD, PARK,
)
from johto_original_maps import ROOT, actor, new_header, register_layout, stair_pair
from ledger_goldenrod_art import CITY as DISTRICT, Tiles, interior_set, block_color, pal_text
from tileset_registration import upsert

CITY = 'GoldenrodCity'
CITY_GATE = 'JohtoRoute35_CityGate'
PARK_GATE = 'JohtoRoute35_ParkGate'
GROUNDS = 'JohtoAthleticGrounds'
DOME = 'JohtoAthleticDome'
GALLERY = 'JohtoAthleticGallery'
TRACK = 'JohtoAthleticTrack'
NEW = ((CITY_GATE, PARK_ROAD), (PARK_GATE, PARK_ROAD), (GROUNDS, PARK),
       (DOME, PARK), (GALLERY, PARK), (TRACK, PARK))
OWNED = tuple(name for name, _ in NEW)
EXTERIOR = 'LedgerAthleticGrounds'
INTERIOR = 'LedgerAthleticInterior'
POSTS = ((4, 13), (4, 5), (19, 5), (19, 13))


def register(write, outdoor, indoor):
    def private_colors(path, value):
        # Match the uncovered corners of the roof to General grass. These
        # two swatches are used only by the custom glass canopy.
        if path.endswith('/palettes/12.pal'):
            colors = list(DISTRICT[0])
            colors[12:14] = ['73c5a4', 'a4d5c5']
            value = pal_text(colors)
        write(path, value)

    blocks = (
        outdoor.registers(private_colors, 'data/tilesets/secondary/ledger_athletics', EXTERIOR, 'NULL'),
        indoor.registers(write, 'data/tilesets/primary/ledger_athletics', INTERIOR, 'NULL'),
    )
    begin, end = '// BEGIN LEDGER ATHLETICS', '// END LEDGER ATHLETICS'
    for key in ('graphics', 'metatiles', 'headers', 'externs'):
        path = 'include/tilesets.h' if key == 'externs' else f'src/data/tilesets/{key}.h'
        body = '\n'.join(b[key] for b in blocks)
        text = begin + '\n#if !IS_FRLG\n' + body + '\n#endif\n' + end
        write(path, upsert((ROOT/path).read_text(), begin, end, text, externs=key == 'externs'))


def dome_facade(s, bank, x, y):
    """A ribbed glass vault over a timber colonnade. Both entry bays open."""
    art = Image.new('P', (192, 96), 12)
    d = ImageDraw.Draw(art)
    for xx in range(0, 192, 8):
        d.point((xx, xx % 7 + 2), 13)
        d.point((xx+3, xx % 11 + 11), 13)
    # Colored canopy tiers follow the arch down into the two side wings.
    for offset, ink in ((0, 1), (2, 11), (5, 10), (22, 9)):
        d.pieslice((9+offset, offset, 182-offset, 107+offset), 180, 360, fill=ink)
    for xx in (18, 35, 52, 69, 87, 104, 122, 139, 156, 173):
        top = int(54 - 54 * (1 - ((xx - 96)/87)**2)**0.5)
        d.line((xx, top, xx + (xx-96)//10, 55), fill=1, width=3)
        d.line((xx+1, top, xx + (xx-96)//10 + 1, 55), fill=11)
    for dy in (12, 28, 42):
        d.arc((9, dy, 182, 107+dy), 180, 360, fill=1, width=2)
    # The finish flags on the flanking posts mark the outer collision.
    for xx in (0, 178):
        d.rectangle((xx+2, 33, xx+11, 54), fill=1)
        d.rectangle((xx+4, 35, xx+9, 54), fill=6)
        d.rectangle((xx, 34, xx+13, 37), fill=1)
        d.line((xx+2, 35, xx+11, 35), fill=14)
        for row in range(3):
            for col in range(2):
                color = 5 if (row+col)%2 else 1
                d.rectangle((xx+4+col*3, 39+row*3, xx+6+col*3, 41+row*3), fill=color)
    d.rectangle((0, 53, 191, 95), fill=1)
    d.rectangle((1, 55, 190, 93), fill=3)
    d.rectangle((1, 56, 190, 59), fill=14)
    d.rectangle((1, 60, 190, 67), fill=6)
    for xx in range(3, 190, 16):
        d.rectangle((xx, 69, xx+9, 86), fill=9, outline=1)
        d.line((xx+1, 71, xx+8, 71), fill=11)
        d.line((xx+3, 74, xx+7, 74), fill=10)
        d.rectangle((xx-2, 68, xx-1, 92), fill=4)
    d.rectangle((66, 60, 125, 95), fill=2, outline=1)
    d.rectangle((70, 62, 121, 92), fill=4)
    d.rectangle((80, 74, 111, 95), fill=1)
    d.rectangle((81, 75, 110, 78), fill=10)
    d.rectangle((80, 92, 111, 94), fill=14)
    d.rectangle((60, 58, 131, 67), fill=6, outline=1)
    d.line((62, 60, 129, 60), fill=7)
    d.ellipse((83, 47, 108, 72), fill=14, outline=1)
    d.ellipse((86, 50, 105, 69), fill=9)
    for dx in (0, 7):
        d.line((88+dx, 55, 93+dx, 60, 88+dx, 65), fill=5, width=2)
    # Leave blank roof corners open. Step the footprint with the arch.
    for j, left in enumerate((2, 1, 0, 0, 0, 0)):
        for i in range(left, 12-left):
            cell = art.crop((i*16, j*16, i*16+16, j*16+16))
            door = j == 5 and i in (5, 6)
            s.set(x+i, y+j, (0x3000 if door else 0x400) | bank.block(cell, 12, 0x60 if door else 0))


def relay_art(bank, art):
    # Exiting a north stair uses the native walk-down onto the landing.
    # A plain ladder would leave an arriving visitor facing the north wall.
    for shade in (1, 2):
        image, d = block_color(2)
        for y in (2, 5, 8, 11, 14):
            d.line((2, y, 13, y), fill=4+y//3)
        art[shade, 'north_stair'] = 0x3000 | bank.block(image, shade, 0x60)
    for name, ground, line in (('lane', 11, 12), ('edge', 11, 6), ('turf', 13, 14)):
        image, d = block_color(ground)
        if name == 'edge':
            d.line((0, 7, 15, 7), fill=line, width=2)
        else:
            d.point([(1, 2), (5, 10), (9, 5), (14, 13)], fill=line)
        art[0, name] = 0x3000 | bank.block(image, 0)
    for ordinal in range(3):
        # Two joined display cases with one identifiable exhibit apiece.
        image = Image.new('P', (32,16), 6)
        d = ImageDraw.Draw(image)
        d.rectangle((0, 1, 31, 15), fill=1)
        d.rectangle((1, 2, 30, 13), fill=8)
        d.line((1, 13, 30, 13), fill=9)
        d.rectangle((3, 3, 28, 11), fill=3)
        if ordinal == 0:
            d.line((8, 9, 24, 5), fill=12, width=3)
            d.line((11, 8, 20, 6), fill=13, width=2)
        elif ordinal == 1:
            for x in (7, 17):
                d.rectangle((x, 6, x+4, 10), fill=1)
                d.polygon([(x+1, 6), (x+3, 6), (x+7, 10), (x+1, 10)], fill=15)
                d.line((x, 10, x+7, 10), fill=6)
        else:
            d.ellipse((12, 4, 19, 11), fill=10, outline=1)
            d.line((11, 9, 20, 9), fill=10, width=2)
        for half in (0, 1):
            cell = image.crop((half*16, 0, (half+1)*16, 16))
            art[2, (ordinal,half)] = 0x400 | bank.block(cell, 2)
    for number, ink in enumerate((12, 10, 14, 4), 1):
        image, d = block_color(13)
        d.rectangle((1, 2, 14, 15), fill=1)
        d.rectangle((2, 1, 13, 12), fill=ink)
        for i in range(number):
            x = 7 - (number-1) * 1.5 + i*3
            d.line((x, 4, x, 9), fill=1, width=2)
        art[0, number] = 0x400 | bank.block(image, 0)


def info(s, m, point, label, line, say, tile=SIGN):
    sign(s, m, *point, 'BLPark_' + label, line, say, artwork=tile)


def fixture(m, point, script):
    m['bg_events'].append(dict(type='sign', x=point[0], y=point[1], elevation=0,
        player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script=script))


def new_scene(width, height, shade, art):
    s = Scene(width, height, art[shade, 'void'])
    s.rect(0, 1, width, height-1, art[shade, 'side'])
    s.rect(1, 2, width-2, height-3, art[shade, 'floor'])
    s.rect(1, 1, width-2, 1, art[shade, 'wall'])
    for xx in range(2, width-2, 4):
        s.rect(xx, 1, 2, 1, art[shade, 'window'])
    return s


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(name in maps for name in OWNED):
        return {}
    # All graphic output lives in two private banks. The city and Route 35
    # share no new art, even on the strips drawn by the scrolling camera.
    outdoor = Tiles(ROOT/'data/tilesets/secondary/western_city', [0x202, *range(0x3DF, 0x3E8)])
    outdoor.attrs.extend([0] * (512 - len(outdoor.attrs)))
    outdoor.metas.extend([0] * (4096 - len(outdoor.metas)))
    indoor = Tiles()
    art = interior_set(indoor)
    relay_art(indoor, art)
    configs = {CITY_GATE:(12, 12, 2), PARK_GATE:(16, 12, 1),
               DOME:(22, 15, 1), GALLERY:(20, 13, 2), TRACK:(24, 19, 0)}
    scenes = {name:new_scene(*config, art) for name,config in configs.items()}
    for name in (PARK_ROAD, PARK, CITY):
        scene = Scene(*sizes[name], GRASS)
        scene.cells = tiles[name]
        scenes[name] = scene

    def furnish(name, kind, x, y, w=1, h=1):
        scenes[name].rect(x, y, w, h, art[configs[name][2], kind])

    def link(first, point, second, landing):
        stair_pair(maps[first], point, maps[second], landing)

    def guide(name, x, y, sprite, label, line, facing='DOWN'):
        maps[name]['object_events'].append(actor(x, y, sprite, 'BLPark_' + label, facing))
        say('BLPark_' + label, line)

    # Reuse the exact brickwork and paired opening tiles from the adjacent
    # station. Neither the station nor the underground walk changes.
    city = scenes[CITY]
    for yy in range(5, 9):
        for dest, source in enumerate((32, 35, 36, 41), 21):
            assert city.get(dest, yy) == GRASS
            city.set(dest, yy, city.get(source, yy))
    info(city, maps[CITY], (20, 9), 'CitySign', 'NORTH LODGE. Covered passage to ROUTE 35.', say)
    road, park = scenes[PARK_ROAD], scenes[PARK]
    for scene, area, x, y, label, text in (
        (road, PARK_ROAD, 9, 25, 'SouthSign', 'SOUTH LODGE. Return to GOLDENROD by the lower doors.'),
        (road, PARK_ROAD, 10, 4, 'NorthSign', 'PARK GATE. West stairs for the ATHLETIC DOME. East for NATIONAL PARK.'),
        (park, PARK, 10, 27, 'ParkSign', 'ATHLETIC DOME. Take the west stairs inside. South exit to ROUTE 35.'),
    ):
        building(scene, x, y, 0x3DF, 3, 3, 1)
        scene.rect(x, y+3, 4, 1, PAVING)
        info(scene, maps[area], (x, y+3), label, text, say)
    # The lodge closes the former east approach to the north bank. Open a
    # level two-tile shore at the west so old saves can still leave on foot.
    road.rect(2, 6, 2, 8, GRASS)
    road.flowers([(2, 7), (2, 8), (2, 12)])
    assert road.get(9, 7) == 0x1170
    for xx in (6, 7):
        furnish(CITY_GATE, 'carpet', xx-1, 3, 1, 8)
        furnish(CITY_GATE, 'exit', xx-1, 11)
        link(CITY, (xx+16, 8), CITY_GATE, (xx-1, 11))
    furnish(CITY_GATE, 'north_stair', 5, 2)
    link(PARK_ROAD, (10, 27), CITY_GATE, (5, 2))
    furnish(CITY_GATE, 'rack', 2, 3, 2)
    furnish(CITY_GATE, 'plant', 9, 3)
    furnish(CITY_GATE, 'bench', 8, 8, 2)
    furnish(CITY_GATE, 'machine', 3, 9)
    fixture(maps[CITY_GATE], (3, 9), 'Johto_AtlasBoard')
    guide(CITY_GATE, 3, 6, 'POLICEMAN', 'CityGuide',
          'The park lodge is by the pond. Walk north from the stairs to find it.', 'RIGHT')

    maps[GROUNDS] = new_header(GROUNDS, maps[PARK]['region_map_section'], 'MUS_ROUTE119', outdoor=True)
    ground = scenes[GROUNDS] = Scene(32, 28, TREES)
    ground.rect(4, 4, 24, 20, GRASS)
    ground.forest_edge()
    ground.rect(14, 10, 4, 10, PAVING)
    ground.rect(7, 13, 19, 3, PAVING)
    ground.trail([(7, 15), (7, 5), (24, 5), (24, 15)], PATH, width=2)
    ground.rect(16, 20, 8, 2, PAVING)
    ground.rect(20, 19, 4, 3, PAVING)
    ground.rect(6, 19, 7, 3, PATH)
    ground.rect(8, 16, 2, 3, PATH)
    for x,y in ((4, 5), (25, 5), (5, 17), (26, 19), (13, 21), (17, 22),
                (8, 12), (8, 11), (22, 12), (22, 11), (10, 6), (20, 6)):
        ground.rect(x, y, 2, 1, FLOWERS)
    dome_facade(ground, outdoor, 10, 6)
    building(ground, 21, 16, 0x3DF, 3, 3, 1)
    info(ground, maps[GROUNDS], (21, 19), 'Return', 'NATIONAL PARK and ROUTE 35 through this gate.', say)
    info(ground, maps[GROUNDS], (13, 12), 'DomePost', 'ATHLETIC DOME. Relay practice, gallery and refreshments.', say)
    guide(GROUNDS, 10, 20, 'RUNNING_TRIATHLETE_F', 'Starter',
          'I practice starts on the dirt here. Inside, the track has four posts to tag in order.')
    guide(GROUNDS, 24, 12, 'RUNNING_TRIATHLETE_M', 'Runner',
          'I run the outside loop to warm up. The last stretch smells like flowers.', 'LEFT')

    furnish(PARK_GATE, 'carpet', 7, 4, 2, 7)
    furnish(PARK_GATE, 'carpet', 3, 4, 10, 2)
    furnish(PARK_GATE, 'exit', 7, 11)
    link(PARK_ROAD, (11, 6), PARK_GATE, (7, 11))
    furnish(PARK_GATE, 'north_stair', 3, 2)
    link(GROUNDS, (22, 18), PARK_GATE, (3, 2))
    furnish(PARK_GATE, 'north_stair', 12, 2)
    link(PARK, (11, 29), PARK_GATE, (12, 2))
    furnish(PARK_GATE, 'bench', 2, 8, 3)
    furnish(PARK_GATE, 'plant', 5, 8)
    furnish(PARK_GATE, 'plant', 10, 8)
    furnish(PARK_GATE, 'table', 11, 8, 3)
    guide(PARK_GATE, 7, 3, 'MAN_1', 'ParkGuide',
          'West stairs to the DOME. East stairs to the park. South is the pond on ROUTE 35.')
    guide(PARK_GATE, 12, 7, 'WOMAN_3', 'ParkClerk',
          'The runners pass here in pairs. I can hear their shoes from the lake.')

    furnish(DOME, 'carpet', 10, 4, 2, 10)
    furnish(DOME, 'carpet', 3, 4, 16, 2)
    furnish(DOME, 'bench', 3, 9, 4)
    furnish(DOME, 'bench', 3, 11, 4)
    furnish(DOME, 'plant', 2, 8)
    furnish(DOME, 'plant', 19, 8)
    furnish(DOME, 'machine', 14, 7, 3)
    furnish(DOME, 'counter', 14, 9, 5)
    furnish(DOME, 'rack', 8, 2, 6)
    for xx in (10, 11):
        furnish(DOME, 'exit', xx, 14)
        link(GROUNDS, (xx+5, 11), DOME, (xx, 14))
    for xx, room, dest in ((3, TRACK, (11, 17)), (18, GALLERY, (10, 11))):
        furnish(DOME, 'north_stair', xx, 2)
        furnish(room, 'stairs', *dest)
        link(DOME, (xx, 2), room, dest)
    guide(DOME, 8, 7, 'RUNNING_TRIATHLETE_M', 'Usher',
          'The left stairs lead to the track. The right stairs lead to the gallery. Drinks are by the benches.')
    maps[DOME]['object_events'].append(actor(16, 8, 'WOMAN_1', 'BLPark_Drinks'))
    for x, title, line in ((4, 'Baton', 'RELAY BATON. The scuffed end tells you which hand held it last.'),
                           (9, 'Spikes', 'TRACK SHOES. Fine spikes for cinder. Flat soles for the indoor lanes.'),
                           (14, 'Bell', 'LAP BELL. The official rings it when the leader starts the final lap.')):
        for half in range(2):
            furnish(GALLERY, ((x-4)//5, half), x+half, 5)
        furnish(GALLERY, 'carpet', x, 6, 2)
        for xx in (x, x+1):
            fixture(maps[GALLERY], (xx, 5), 'BLPark_'+title)
        say('BLPark_'+title, line, 'SIGN')
    furnish(GALLERY, 'bench', 4, 9, 3)
    furnish(GALLERY, 'bench', 13, 9, 3)
    furnish(GALLERY, 'rack', 7, 2, 6)
    guide(GALLERY, 3, 3, 'EXPERT_F', 'Curator',
          'Each table holds a different piece of equipment. Look at the wear on that baton.')

    # The striped gates are floor markings. Only the four numbered posts
    # and the camera benches are solid. All four track lanes loop freely.
    furnish(TRACK, 'lane', 2, 3, 20, 13)
    furnish(TRACK, 'turf', 4, 5, 16, 9)
    furnish(TRACK, 'edge', 4, 4, 16)
    furnish(TRACK, 'edge', 4, 14, 16)
    furnish(TRACK, 'bench', 9, 7, 6)
    furnish(TRACK, 'bench', 9, 11, 6)
    for index, point in enumerate(POSTS, 1):
        furnish(TRACK, index, *point)
        fixture(maps[TRACK], point, f'BLPark_Post{index}')
    guide(TRACK, 11, 9, 'EXPERT_M', 'Coach',
          'Tag the four posts with A. Start at the bottom left. Go clockwise. Count the stripes on each post.')
    register(write, outdoor, indoor)
    for name in OWNED:
        s = scenes[name]
        if name == GROUNDS:
            primary, secondary, border = 'gTileset_General', 'gTileset_'+EXTERIOR, TREES
        else:
            primary, secondary, border = 'gTileset_'+INTERIOR, 'gTileset_GenericBuilding', art[configs[name][2], 'void']
        register_layout(maps[name], layouts, by_layout, s.width, s.height, primary, secondary, write, border)
        tiles[name], sizes[name] = s.cells, (s.width, s.height)
    scripts = {n: f'{n}_MapScripts::\n    .byte 0\n' for n in OWNED}
    scripts[DOME] += BEVERAGES
    scripts[TRACK] += relay_scripts()
    return scripts


BEVERAGES = r'''BLPark_Drinks::
    lock
    faceplayer
    message gText_HowMayIServeYou
    waitmessage
    pokemart BLPark_DrinksList
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

    .align 2
BLPark_DrinksList:
    .2byte ITEM_FRESH_WATER
    .2byte ITEM_SODA_POP
    .2byte ITEM_LEMONADE
    pokemartlistend
'''


def relay_scripts():
    """Session-local relay. Restart at the first post, with no flags or prizes."""
    turns = ('First tag! Run north.', 'Second tag! Head east.',
             'Third tag! Head south.', 'Four clean tags! Lap complete.')
    result = ''
    for index, line in enumerate(turns, 1):
        result += f'BLPark_Post{index}::\n    lockall\n'
        if index > 1:
            result += f'    goto_if_ne VAR_TEMP_1, {index-1}, BLPark_Missed\n'
        result += f'''    setvar VAR_TEMP_1, {index % 4}
    playse SE_PIN
    msgbox BLPark_Tag{index}, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Tag{index}:
    .string "{line}$"
'''
    return result + r'''BLPark_Missed::
    setvar VAR_TEMP_1, 0
    msgbox BLPark_Miss, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Miss:
    .string "Missed a post! Start again\nat the bottom left.$"
'''
