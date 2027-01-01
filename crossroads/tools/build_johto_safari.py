"""Original Black Ledger cliff coast, approach trails, and wetland grounds."""

import json
import struct
import textwrap
from copy import deepcopy
from pathlib import Path

EXISTING = (
    'JohtoRoute47', 'JohtoRoute48', 'CliffEdgeGate_1F', 'CliffCave_1F',
    'CliffCave_2F', 'SafariZoneGate', 'SafariReception', 'SafariWetlands',
)
NEW = (
    ('SafariFieldStation', 'SafariWetlands'),
    ('CliffObservatory_1F', 'JohtoRoute47'),
    ('CliffObservatory_2F', 'CliffObservatory_1F'),
    ('SafariGateClinic', 'SafariZoneGate'),
    ('SafariGateMart', 'SafariZoneGate'),
)
OWNED = EXISTING + tuple(name for name, _ in NEW)
ROOT = Path(__file__).resolve().parents[2]
HEALS = (dict(id='HEAL_LOCATION_LEDGER_SAFARI', map='MAP_SAFARI_ZONE_GATE',
              x=6, y=12, respawn_map='MAP_SAFARI_GATE_CLINIC',
              respawn_npc='LOCALID_LEDGER_SAFARI_NURSE'),)
ARCHITECTURE = Path(__file__).resolve().parents[1] / 'art/western/architecture.json'

GRASS = 0x3001
FLOWERS = 0x3004
PATH = 0x3202
SAND = 0x3121
PLANKS = 0x3336
WATER = 0x1170
TREES = 0x04C6
SIGN = 0x0403
CAVE_FLOOR = 0x3201
CAVE_VOID = 0x0645
CAVE_CAP = 0x060B
CAVE_FACE = 0x0610
CAVE_EXIT = 0x323C
CAVE_LADDER = 0x323F
CAVE_MOUTH = 0x00A7
ROOM_FLOOR = 0x3220
ROOM_WALL = 0x0615
ROOM_VOID = 0x0601
SOUTH_MAT = 0x0208

# The paired offsets are existing map data. Preserve all three visible lanes.
SEAMS = (
    ('JohtoRoute47', (23, 0), 'JohtoRoute48', (13, 39), PATH),
    ('JohtoRoute48', (13, 0), 'SafariZoneGate', (15, 31), PATH),
    ('SafariZoneGate', (15, 0), 'SafariWetlands', (19, 39), PLANKS),
)


class Ground:
    def __init__(self, shape, fill):
        self.width, self.height = shape
        self.tiles = [fill] * (self.width * self.height)

    def rectangle(self, x, y, w, h, tile):
        assert 0 <= x < x + w <= self.width and 0 <= y < y + h <= self.height
        for row in range(y, y + h):
            start = row * self.width + x
            self.tiles[start:start + w] = [tile] * w

    def set(self, x, y, tile):
        self.rectangle(x, y, 1, 1, tile)

    def stamp(self, x, y, rows):
        for j, row in enumerate(rows):
            for i, tile in enumerate(row):
                self.set(x + i, y + j, tile)

    def trail(self, points, tile=PATH):
        for (x, y), (xx, yy) in zip(points, points[1:]):
            assert x == xx or y == yy
            if y == yy:
                self.rectangle(min(x, xx), y - 1, abs(xx - x) + 1, 3, tile)
            else:
                self.rectangle(x - 1, min(y, yy), 3, abs(yy - y) + 1, tile)

    def wood(self, x, y):
        self.stamp(x, y, (
            (0x05D4, 0x05D5),
            (0x05DC, 0x05DD),
            (0x07E8, 0x07E9),
        ))

    def pond(self, x, y, w, h):
        self.rectangle(x - 1, y - 1, w + 2, h + 2, SAND)
        self.rectangle(x, y, w, h, WATER)
        self.rectangle(x, y, 1, h, 0x1125)
        self.rectangle(x + w - 1, y, 1, h, 0x1123)

    def foliage(self, positions):
        for x, y in positions:
            self.wood(x, y)

    def cliff(self, x, y, w, h):
        self.rectangle(x, y, w, h, 0x0479)
        self.rectangle(x, y, w, 1, 0x0469)
        self.set(x, y, 0x0468)
        self.set(x + w - 1, y, 0x046A)
        self.rectangle(x, y + 1, 1, h - 2, 0x0478)
        self.rectangle(x + w - 1, y + 1, 1, h - 2, 0x047A)
        self.rectangle(x, y + h - 1, w, 1, 0x047C)
        self.set(x, y + h - 1, 0x047B)
        self.set(x + w - 1, y + h - 1, 0x047D)



def route47(ground, architecture):
    ground.rectangle(2, 2, 44, 25, GRASS)
    ground.rectangle(2, 22, 44, 7, SAND)
    ground.rectangle(3, 26, 12, 4, WATER)
    ground.rectangle(22, 25, 24, 5, WATER)
    ground.rectangle(4, 25, 9, 1, WATER)
    ground.rectangle(24, 24, 18, 1, WATER)
    ground.rectangle(2, 29, 20, 1, SAND)
    # Shore off the south side is closed by an unbroken line of visible rocks.
    ground.rectangle(2, 30, 44, 1, 0x04BD)
    ground.cliff(3, 4, 16, 6)
    ground.cliff(30, 3, 15, 8)
    ground.cliff(24, 5, 7, 4)
    ground.cliff(15, 21, 6, 4)
    ground.foliage(((5, 13), (5, 19), (10, 19), (14, 12),
                    (20, 6), (36, 16), (39, 18), (44, 13)))
    ground.trail(((24, 0), (24, 16), (32, 16), (32, 13), (38, 13),
                  (38, 11)))
    ground.trail(((28, 9), (28, 16)))
    ground.trail(((24, 16), (24, 20), (20, 20)))
    ground.trail(((20, 20), (22, 20), (22, 27), (18, 27), (18, 25)), SAND)
    ground.rectangle(23, 18, 3, 4, PATH)
    ground.rectangle(34, 20, 5, 2, FLOWERS)
    ground.trail(((24, 16), (9, 16)), SAND)
    facade(ground, architecture['lighthouse'], 8, 11)
    for x, y in ((18, 24), (28, 8), (38, 10)):
        ground.set(x, y, CAVE_MOUTH)


def route48(ground):
    ground.rectangle(2, 2, 24, 36, GRASS)
    ground.pond(4, 10, 6, 13)
    ground.rectangle(5, 10, 4, 1, 0x112B)
    ground.rectangle(18, 5, 6, 10, FLOWERS)
    ground.rectangle(18, 26, 5, 8, FLOWERS)
    ground.cliff(3, 28, 7, 4)
    ground.foliage(((3, 4), (6, 5), (9, 3), (20, 4), (23, 9),
                    (3, 25), (7, 33), (20, 17), (23, 20), (22, 34),
                    (4, 35), (8, 17)))
    ground.trail(((14, 0), (14, 7), (12, 7), (12, 19), (15, 19),
                  (15, 26), (12, 26), (12, 34), (14, 34), (14, 39)))
    ground.trail(((15, 22), (20, 22), (20, 24)))
    # The curve widens by the pond; flowers remain foot-walkable.
    ground.rectangle(10, 10, 2, 9, GRASS)
    ground.rectangle(17, 27, 2, 4, FLOWERS)


def facade(ground, architecture, x, y):
    for row in range(architecture['height']):
        for col in range(architecture['width']):
            tile = architecture['start'] + row * architecture['width'] + col
            if (col, row) != (architecture['door_x'], architecture['door_y']):
                tile |= 0x0400
            ground.set(x + col, y + row, tile)


def safari_gate(ground, architecture):
    ground.rectangle(2, 2, 28, 28, GRASS)
    ground.rectangle(9, 7, 16, 22, PATH)
    ground.rectangle(4, 12, 5, 7, FLOWERS)
    ground.rectangle(25, 19, 3, 6, FLOWERS)
    ground.foliage(((3, 4), (8, 3), (22, 3), (26, 5), (26, 11),
                    (4, 20), (4, 25), (25, 25), (21, 27), (7, 26),
                    (10, 4), (18, 4)))
    ground.trail(((16, 31), (16, 28), (19, 28), (19, 17), (16, 17),
                  (16, 7)))
    ground.trail(((16, 0), (16, 7)), PLANKS)
    ground.rectangle(10, 20, 8, 6, PATH)
    facade(ground, architecture['barn'], 12, 21)
    ground.rectangle(4, 12, 7, 3, PATH)
    ground.rectangle(21, 14, 7, 3, PATH)
    # Existing Black Ledger clinic and shop building art with a single door.
    ground.stamp(5, 8, (
        (0x0448, 0x0449, 0x044A, 0x044B),
        (0x0450, 0x0451, 0x0452, 0x0453),
        (0x0458, 0x0459, 0x045A, 0x045B),
        (0x0460, 0x0061, 0x0462, 0x0463),
    ))
    ground.stamp(22, 10, (
        (0x0428, 0x0429, 0x0429, 0x042B),
        (0x0430, 0x0431, 0x0432, 0x0433),
        (0x0438, 0x0439, 0x043A, 0x043B),
        (0x0460, 0x0041, 0x0442, 0x0443),
    ))


def wetlands(ground, architecture):
    ground.rectangle(2, 2, 36, 36, GRASS)
    ground.pond(4, 12, 11, 16)
    ground.pond(5, 10, 9, 3)
    ground.pond(5, 27, 8, 3)
    ground.pond(26, 21, 10, 10)
    ground.pond(28, 19, 6, 3)
    ground.pond(27, 30, 7, 3)
    # Keep broad, continuous water between the narrow shoulders of each basin.
    ground.rectangle(6, 12, 7, 2, WATER)
    ground.rectangle(6, 26, 6, 2, WATER)
    ground.rectangle(29, 21, 4, 2, WATER)
    ground.rectangle(28, 29, 5, 2, WATER)
    ground.rectangle(17, 4, 8, 5, FLOWERS)
    ground.rectangle(6, 33, 5, 3, FLOWERS)
    ground.foliage(((3, 4), (6, 7), (9, 6), (31, 5), (34, 7), (35, 15),
                    (4, 31), (7, 32), (12, 34), (31, 34), (35, 33),
                    (11, 3), (25, 3), (25, 33), (3, 16)))
    ground.trail(((20, 39), (20, 26), (19, 26), (19, 13)), PLANKS)
    ground.trail(((19, 13), (19, 11), (24, 11), (24, 16), (30, 16),
                  (30, 18)), SAND)
    ground.trail(((19, 18), (11, 18), (11, 22), (8, 22)), PLANKS)
    ground.trail(((20, 28), (24, 28), (24, 26), (30, 26),
                  (30, 24), (34, 24)), PLANKS)
    ground.rectangle(26, 12, 5, 5, SAND)
    facade(ground, architecture['house'], 27, 12)


def lodge(ground):
    ground.rectangle(1, 1, ground.width - 2, ground.height - 2, ROOM_FLOOR)
    ground.rectangle(1, 1, ground.width - 2, 2, ROOM_WALL)
    ground.rectangle(1, ground.height - 2, ground.width - 2, 1, ROOM_WALL)


def bookshelf(ground, x, y):
    ground.stamp(x, y, ((0x0779, 0x077A), (0x0781, 0x0782), (0x3389, 0x338A)))


def display(ground, x, y):
    ground.stamp(x, y, ((0x0766, 0x0767), (0x076E, 0x076F), (0x3376, 0x3377)))


def desk(ground, x, y):
    ground.stamp(x, y, ((0x376A, 0x376B), (0x3772, 0x3773)))


def gate_house(ground):
    lodge(ground)
    ground.rectangle(1, 17, 26, 4, ROOM_WALL)
    ground.rectangle(2, 9, 24, 1, 0x3221)
    ground.rectangle(9, 10, 7, 7, 0x3221)
    ground.rectangle(9, 17, 3, 2, ROOM_FLOOR)
    ground.rectangle(13, 17, 3, 2, ROOM_FLOOR)
    ground.set(10, 19, SOUTH_MAT)
    ground.set(14, 19, SOUTH_MAT)
    for x, y in ((2, 8), (6, 6), (17, 14), (23, 14), (25, 8)):
        ground.set(x, y, 0x0622)
    display(ground, 5, 2)
    display(ground, 24, 1)
    bookshelf(ground, 19, 2)
    desk(ground, 4, 12)
    desk(ground, 21, 11)


def reception(ground):
    lodge(ground)
    ground.rectangle(5, 7, 4, 4, 0x3221)
    bookshelf(ground, 10, 1)
    display(ground, 6, 2)
    desk(ground, 2, 6)
    desk(ground, 10, 7)
    ground.set(1, 4, 0x0622)
    ground.set(12, 4, 0x0622)
    ground.set(12, 9, 0x0622)
    ground.set(7, 10, ROOM_FLOOR)
    ground.set(7, 11, SOUTH_MAT)


def field_station(ground):
    lodge(ground)
    ground.rectangle(2, 7, 5, 3, 0x3221)
    bookshelf(ground, 2, 2)
    display(ground, 10, 1)
    ground.stamp(8, 2, ((0x0738, 0x0738), (0x0756, 0x0757), (0x335E, 0x335F)))
    desk(ground, 10, 7)
    ground.set(1, 6, 0x0622)
    ground.set(12, 5, 0x0622)
    ground.set(7, 10, ROOM_FLOOR)
    ground.set(7, 11, SOUTH_MAT)


def cavern(ground, passages, boulders, ladder, exit_x, pools=()):
    for x, y, w, h in passages:
        ground.rectangle(x, y, w, h, CAVE_FLOOR)
    floor = {(i % ground.width, i // ground.width) for i, tile in enumerate(ground.tiles)
             if tile == CAVE_FLOOR}
    for y in range(1, ground.height - 1):
        for x in range(1, ground.width - 1):
            if (x, y) in floor:
                continue
            if (x, y + 1) in floor:
                ground.set(x, y, CAVE_FACE)
            elif any(p in floor for p in ((x - 1, y), (x + 1, y), (x, y - 1))):
                ground.set(x, y, CAVE_CAP)
    for x, y, w, h in pools:
        ground.rectangle(x, y, w, h, WATER)
    for x, y in boulders:
        ground.set(x, y, 0x0603 if (x + y) % 2 else 0x0602)
    ground.set(25, 2, SIGN)
    ground.set(*ladder, CAVE_LADDER)
    ground.set(exit_x, 19, CAVE_EXIT)
    ground.set(exit_x, 20, 0x060C)


def cliff_cave_upper(ground):
    cavern(ground, (
        (2, 3, 7, 7), (8, 6, 10, 4), (16, 3, 10, 5), (22, 2, 4, 2),
        (14, 8, 4, 6), (5, 12, 12, 5), (8, 15, 6, 4), (10, 19, 1, 1),
        (17, 11, 8, 5), (22, 7, 3, 5),
    ), ((5, 6), (7, 5), (10, 8), (15, 12), (19, 4), (23, 9), (21, 12),
        (6, 15), (12, 16), (17, 15)), (22, 4), 10)


def cliff_cave_lower(ground):
    cavern(ground, (
        (2, 3, 9, 14), (5, 15, 14, 3), (12, 8, 7, 10), (14, 16, 6, 3),
        (14, 19, 1, 1), (17, 3, 9, 10), (22, 2, 4, 2),
    ), ((3, 7), (8, 6), (7, 13), (4, 14), (10, 16), (13, 13), (15, 11),
        (16, 17), (21, 11), (24, 6), (20, 4)), (5, 16), 14,
        ((4, 8, 4, 4), (5, 7, 2, 1), (19, 6, 4, 4), (20, 10, 2, 1)))


def observatory(ground, upper=False):
    lodge(ground)
    ground.rectangle(1, ground.height - 3, ground.width - 2, 1, ROOM_FLOOR)
    ground.rectangle(5, 6, 4, 4, 0x3221)
    bookshelf(ground, 2, 2)
    display(ground, 10, 1)
    desk(ground, 2, 7)
    if upper:
        display(ground, 5, 2)
        ground.set(3, 5, 0x0622)
        ground.set(10, 7, 0x0622)
    else:
        bookshelf(ground, 5, 2)
        desk(ground, 10, 7)
        ground.set(7, 10, ROOM_FLOOR)
        ground.set(7, 11, SOUTH_MAT)
    ground.set(11, 4, 0x33FC)


def lodge_header(name, template, layouts, by_layout, write):
    stem = 'CLIFF_OBSERVATORY_' + name[-2] + '_F' if name.startswith('CliffObservatory') else 'SAFARI_FIELD_STATION'
    layout_id = 'LAYOUT_' + stem
    layout = dict(by_layout[template['layout']])
    layout.update(id=layout_id, name=name + '_Layout',
                  border_filepath=f'data/layouts/{name}/border.bin',
                  blockdata_filepath=f'data/layouts/{name}/map.bin')
    if layout_id not in by_layout:
        layouts.append(layout)
        by_layout[layout_id] = layout
    else:
        assert by_layout[layout_id] == layout
    write(layout['border_filepath'], struct.pack('<4H', *([ROOM_VOID] * 4)))
    record = blank_events(name, 'MAP_' + stem, layout_id, template)
    return record, (layout['width'], layout['height'])


def public_service(name, destination, maps, sizes, tiles, by_layout, entry, interior):
    # Keep the preexisting, complete standard service interiors and logic.
    layout_id, music = ('LAYOUT_OLIVINE_POKEMON_CENTER_1F', 'MUS_POKE_CENTER') if name == 'SafariGateClinic' else ('LAYOUT_MART', 'MUS_POKE_MART')
    record = blank_events(name, destination, layout_id, maps['SafariReception'])
    record['music'] = music
    layout = by_layout[record['layout']]
    data = (ROOT / layout['blockdata_filepath']).read_bytes()
    tiles[name] = list(struct.unpack(f'<{len(data) // 2}H', data))
    sizes[name] = layout['width'], layout['height']
    gate = maps['SafariZoneGate']
    link(gate, *entry, record, 0)
    for x, y in interior:
        link(record, x, y, gate, len(gate['warp_events']) - 1)
    maps[name] = record
    return record


def blank_events(name, map_id, layout_id, existing):
    record = deepcopy(existing)
    record.update(id=map_id, name=name, layout=layout_id)
    for key in ('object_events', 'bg_events', 'warp_events', 'coord_events'):
        record[key] = []
    return record


def link(record, x, y, destination, index):
    record['warp_events'].append(dict(x=x, y=y, elevation=0,
                                      dest_map=destination['id'], dest_warp_id=str(index)))


def describe(label, message, sign=False):
    lines = textwrap.wrap(message, 28, break_long_words=False, break_on_hyphens=False)
    text = ''.join((r'\p' if i % 2 == 0 else r'\n') * bool(i) + line
                   for i, line in enumerate(lines))
    kind = 'SIGN' if sign else 'NPC'
    return (f'{label}::\n    msgbox {label}_Text, MSGBOX_{kind}\n    end\n'
            f'{label}_Text:\n    .string "{text}$"\n')


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if any(name not in maps for name in EXISTING):
        return {}
    architecture = json.loads(ARCHITECTURE.read_text())
    station = 'SafariFieldStation'
    lower, upper = 'CliffObservatory_1F', 'CliffObservatory_2F'
    clinic_name, mart_name = 'SafariGateClinic', 'SafariGateMart'
    service_names = (clinic_name, mart_name)
    for name in (station, lower, upper):
        maps[name], sizes[name] = lodge_header(name, maps['SafariReception'], layouts, by_layout, write)
    clinic = public_service(clinic_name, 'MAP_SAFARI_GATE_CLINIC', maps, sizes, tiles, by_layout,
                            (6, 11), ((7, 8), (6, 8)))
    mart = public_service(mart_name, 'MAP_SAFARI_GATE_MART', maps, sizes, tiles, by_layout,
                          (23, 13), ((3, 7), (4, 7)))
    guide = maps['SafariReception']['object_events'][0]
    nurse = dict(guide, local_id='LOCALID_LEDGER_SAFARI_NURSE', x=7, y=2,
                 graphics_id='OBJ_EVENT_GFX_NURSE', script='Johto_LedgerSafariNurse')
    clinic['object_events'].append(nurse)
    clerk = dict(guide, local_id='LOCALID_SLATEPORT_MART_CLERK', x=1, y=3,
                 graphics_id='OBJ_EVENT_GFX_MART_EMPLOYEE', script='Olivine_Clerk',
                 movement_type='MOVEMENT_TYPE_FACE_RIGHT')
    mart['object_events'].append(clerk)
    grounds = {name: Ground(sizes[name], TREES if name in (
        'JohtoRoute47', 'JohtoRoute48', 'SafariZoneGate', 'SafariWetlands'
    ) else CAVE_VOID if name.startswith('CliffCave') else ROOM_VOID)
        for name in OWNED if name not in service_names}
    route47(grounds['JohtoRoute47'], architecture)
    route48(grounds['JohtoRoute48'])
    safari_gate(grounds['SafariZoneGate'], architecture)
    wetlands(grounds['SafariWetlands'], architecture)
    gate_house(grounds['CliffEdgeGate_1F'])
    cliff_cave_upper(grounds['CliffCave_1F'])
    cliff_cave_lower(grounds['CliffCave_2F'])
    reception(grounds['SafariReception'])
    field_station(grounds[station])
    observatory(grounds[lower])
    observatory(grounds[upper], upper=True)
    shore = maps['JohtoRoute47']
    link(shore, 9, 15, maps[lower], 0)
    link(maps[lower], 7, 11, shore, len(shore['warp_events']) - 1)
    link(maps[lower], 11, 4, maps[upper], 0)
    link(maps[upper], 11, 4, maps[lower], 1)
    template = maps['SafariReception']
    for name in (lower, upper):
        observer = deepcopy(template['object_events'][0])
        observer.update(x=7, y=5, graphics_id='OBJ_EVENT_GFX_SCIENTIST_1')
        caption = deepcopy(template['bg_events'][0])
        caption.update(x=10, y=2)
        maps[name]['object_events'].append(observer)
        maps[name]['bg_events'].append(caption)
    for x, y in ((5, 12), (22, 14)):
        info = deepcopy(maps['SafariZoneGate']['bg_events'][0])
        info.update(x=x, y=y)
        maps['SafariZoneGate']['bg_events'].append(info)
    info = deepcopy(shore['bg_events'][0])
    info.update(x=8, y=17, script='Johto_LedgerCliffObservatorySign')
    shore['bg_events'].append(info)

    wet = maps['SafariWetlands']
    station_map = maps[station]
    link(wet, 28, 14, station_map, 0)
    link(station_map, 7, 11, wet, len(wet['warp_events']) - 1)
    guide = deepcopy(maps['SafariReception']['object_events'][0])
    guide.update(x=7, y=5, graphics_id='OBJ_EVENT_GFX_SCIENTIST_1',
                 script='Johto_SafariFieldStation_Dialogue')
    station_map['object_events'].append(guide)
    notes = deepcopy(maps['SafariReception']['bg_events'][0])
    notes.update(x=10, y=2, script='Johto_SafariFieldStation_FieldLog')
    station_map['bg_events'].append(notes)
    gate = maps['CliffEdgeGate_1F']
    for x in (8, 16):
        gate_note = deepcopy(gate['bg_events'][0])
        gate_note.update(x=x, y=16)
        gate['bg_events'].append(gate_note)
        grounds['CliffEdgeGate_1F'].set(x, 16, 0x0627)
    station_notes = deepcopy(wet['bg_events'][0])
    station_notes.update(x=26, y=16, script='Johto_SafariWetlands_StationSign')
    wet['bg_events'].append(station_notes)

    messages = {
        'JohtoRoute47': (
            'The stone path goes north to Route 48. The sand track goes to the tidal cave mouth.',
            ('ROUTE 47. North: Route 48. South: tidal cave mouth.',),
        ),
        'JohtoRoute48': (
            'Follow the stone trail north to the Safari Gate. The meadow track ends at the overlook.',
            ('ROUTE 48. North: Safari Gate. South: cliff coast.',),
        ),
        'CliffEdgeGate_1F': (
            'The left door goes to Cianwood. The right door opens on Route 47.',
            ('CLIFF EDGE GATE. West door: Cianwood. East door: Route 47.',
             'Left passage: CIANWOOD CITY.', 'Right passage: ROUTE 47.'),
        ),
        'CliffCave_1F': (
            'The ladder in the east chamber reaches the tidal floor. The south opening leads to the upper coast path.',
            ('LOWER CAVE. Use the ladder to reach the tidal floor.',),
        ),
        'CliffCave_2F': (
            'The water collects in the low parts of the cave. There is a dry path around the pools.',
            ('CLIFF CAVE. West ladder: upper cave. South opening: tidal shore.',),
        ),
        'SafariZoneGate': (
            'The trail guide is in reception. Follow the plank path north for the wetland walks.',
            ('SAFARI GATE. North: wetlands. Southwest: reception.',
             'SAFARI RECEPTION. Trail information.',
             'SAFARI CLINIC. Free Pokemon care.',
             'SAFARI MART. Trail supplies.'),
        ),
        'SafariReception': (
            'The wetland walking loops are open. The field station keeps a log by the northeast trail.',
            ('WETLAND WALK. Stay on the boards beside the pools. The field station is on the northeast trail.',),
        ),
        'SafariWetlands': (
            'The shaded sand trail leads to the field station. Both boardwalk arms are open for viewing.',
            ('SAFARI WETLANDS. Northeast: field station. South: Safari Gate.', 'FIELD STATION. Wetland observations and trail notes.'),
        ),
        lower: (
            'We watch the tide from the upper room. Take the stairs if you would like a look.',
            ('CLIFF OBSERVATORY. The ledger tracks wind and tides for walkers and boat crews.',),
        ),
        upper: (
            'Most afternoons the sea breeze reaches the windows before we can see the wind line.',
            ('OBSERVATION DECK. Watch for a dark ripple on the outer water as the breeze comes in.',),
        ),
        station: (
            'I record the water levels here. After rain, the birds gather on the western pool.',
            ('FIELD LOG. The east pool holds water longer. Reeds shelter small Pokemon along the bank.',),
        ),
    }
    scripts = {
        clinic_name: """SafariGateClinic_MapScripts::
    map_script MAP_SCRIPT_ON_TRANSITION, Johto_LedgerSafariRespawn
    map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
    .byte 0

Johto_LedgerSafariRespawn::
    setrespawn HEAL_LOCATION_LEDGER_SAFARI
    end

Johto_LedgerSafariNurse::
    setvar VAR_0x800B, LOCALID_LEDGER_SAFARI_NURSE
    call Common_EventScript_PkmnCenterNurse
    waitmessage
    waitbuttonpress
    release
    end
""",
        mart_name: 'SafariGateMart_MapScripts::\n    .byte 0\n',
    }
    for name, ground in grounds.items():
        record = maps[name]
        texts = [f'{name}_MapScripts::\n    .byte 0\n']
        dialogue, signs = messages[name]
        label = f'Johto_{name}_CoastGuide'
        record['object_events'][0]['script'] = label
        if name == 'SafariReception':
            texts.append(label + '::\n    goto BlackLedgerSafari_Clerk\n    end\n')
        else:
            texts.append(describe(label, dialogue))
        for i, message in enumerate(signs):
            label = f'Johto_{name}_CoastSign{i}'
            record['bg_events'][i]['script'] = label
            texts.append(describe(label, message, sign=True))
        if name == 'JohtoRoute47':
            texts.append(describe('Johto_LedgerCliffObservatorySign',
                                  'CLIFF OBSERVATORY. Public viewing room upstairs.', sign=True))
        if name in ('JohtoRoute47', 'JohtoRoute48', 'SafariZoneGate', 'SafariWetlands'):
            for event in record['bg_events']:
                ground.set(event['x'], event['y'], SIGN)
        tiles[name] = ground.tiles
        scripts[name] = '\n'.join(texts)

    for a, (ax, ay), b, (bx, by), tile in SEAMS:
        grounds[a].rectangle(ax, ay, 3, 1, tile)
        grounds[b].rectangle(bx, by, 3, 1, tile)
    return scripts
