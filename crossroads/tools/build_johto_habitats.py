"""Black Ledger's twelve connected Safari walks north of the wetland boardwalk."""

from build_johto_safari import Ground, GRASS, TREES, FLOWERS, SAND, SIGN, WATER, PLANKS, describe
from johto_original_maps import actor, layout_name, new_header, register_layout

ENTRANCE = 'SafariWetlands'
OWNED = tuple('Safari' + name for name in (
    'Plains', 'Meadow', 'Savannah', 'Peak', 'RockyBeach', 'Forest',
    'Wetland', 'Marshland', 'Desert', 'Wasteland', 'Mountain', 'Swamp'))
NEW = tuple((name, ENTRANCE) for name in OWNED)
SIZE = (32, 26)
GRASSES = 0x300D
ROCK = 0x04E0
REEF = 0x04BD
# The table is the geographic order on the ground. Each row is one walking
# circuit. Column numbers never determine permanent save IDs.
ROWS = (
    ('Desert', 'Peak', 'Mountain'),
    ('Wasteland', 'Savannah', 'RockyBeach'),
    ('Marshland', 'Forest', 'Wetland'),
    ('Swamp', 'Plains', 'Meadow'),
)
DIRECTIONS = (('up', -1, 0, 'North'), ('right', 0, 1, 'East'),
              ('down', 1, 0, 'South'), ('left', 0, -1, 'West'))


def title(area):
    return 'Rocky Beach' if area == 'RockyBeach' else area


class Habitat(Ground):
    def __init__(self):
        super().__init__(SIZE, TREES)
        self.rectangle(2, 2, 28, 22, GRASS)
        for x, y in ((2, 2), (28, 2), (2, 22), (28, 22)):
            self.rectangle(x, y, 2, 2, TREES)

    def path(self, *points, surface=SAND):
        self.trail(points, surface)
        for x, y in points[1:-1]:
            self.rectangle(x-1, y-1, 3, 3, surface)

    def cliff(self, x, y, w, h, sand=False):
        # A ridge has one base row. Repeating the base on every row makes
        # the face look like stacked boulders.
        top, base = (0x480, 0x490) if sand else (0x468, 0x478)
        for dy in range(h):
            edge = top if dy == 0 else base if dy == h-1 else 0x470
            self.rectangle(x, y+dy, w, 1, edge+1)
            self.set(x, y+dy, edge)
            self.set(x+w-1, y+dy, edge+2)

    def paddock(self, x, y, w, h, tile):
        for dy in range(h):
            inset = int(dy == 0 or dy == h-1)
            self.rectangle(x+inset, y+dy, w-2*inset, 1, tile)

    def pool(self, x, y, w, h):
        self.pond(x, y, w, h)
        # The shallow southern-bank variant has different movement behavior.
        # Use normal water and surfable sand corners throughout.
        self.set(x, y, 0x1146)
        self.set(x+w-1, y, 0x1145)
        self.set(x, y+h-1, 0x111D)
        self.set(x+w-1, y+h-1, 0x111B)

    def grove(self, x, y, cols, rows):
        self.foliage((x+2*i, y+3*j) for j in range(rows) for i in range(cols))

    def cluster(self, tile, *points):
        for point in points:
            self.set(*point, tile)

    def soften(self):
        # Feather the sand into turf without changing collision or elevation.
        old = self.tiles[:]
        for y in range(1, self.height-1):
            for x in range(1, self.width-1):
                i = self.width*y+x
                if old[i] != SAND:
                    continue
                dx = int(old[i+1] == GRASS) - int(old[i-1] == GRASS)
                dy = int(old[i+self.width] == GRASS) - int(old[i-self.width] == GRASS)
                self.set(x, y, SAND+dy*8+dx)


def plains(g):
    g.paddock(4, 5, 7, 9, GRASSES)
    g.paddock(20, 15, 8, 6, GRASSES)
    g.paddock(20, 6, 6, 4, FLOWERS)
    g.foliage(((3, 3), (9, 3), (16, 4), (26, 4), (4, 19), (10, 20), (27, 19)))
    g.cluster(FLOWERS, (6, 18), (7, 19), (12, 9), (25, 13), (9, 14))
    g.path((16, 25), (16, 16), (0, 16))
    g.path((16, 16), (16, 11), (31, 11))
    g.path((16, 11), (16, 8), (13, 8), (13, 0))
    return (18, 15), (13, 13), 'CAMPER', (
        'Look at the tips of the grass. You can see a gust of wind cross the plains before you feel it.')


def meadow(g):
    g.pool(7, 16, 8, 5)
    g.paddock(4, 4, 8, 5, FLOWERS)
    g.paddock(21, 6, 7, 8, FLOWERS)
    g.paddock(18, 17, 9, 5, GRASSES)
    g.foliage(((4, 13), (4, 19), (11, 3), (22, 3), (27, 15), (26, 20)))
    g.path((0, 11), (14, 11), (14, 7), (18, 7), (18, 0))
    g.path((11, 11), (11, 19), surface=PLANKS)
    g.cluster(FLOWERS, (14, 4), (16, 10), (17, 11), (16, 12), (20, 15), (18, 14))
    return (12, 9), (17, 15), 'PICNICKER', (
        'A bee flew right past my lunch. It must have found something sweeter on the east bank.')


def savannah(g):
    g.paddock(3, 5, 8, 7, GRASSES)
    g.paddock(5, 17, 12, 6, GRASSES)
    g.paddock(19, 4, 9, 4, GRASSES)
    g.pool(23, 15, 5, 4)
    g.path((13, 0), (13, 10), (31, 10))
    g.path((0, 15), (13, 15), (13, 10))
    g.path((18, 10), (18, 19), (21, 19), (21, 25))
    g.foliage(((4, 3), (6, 9), (15, 4), (20, 12), (26, 20), (3, 20)))
    g.cluster(ROCK, (9, 12), (6, 13), (16, 8), (14, 17), (23, 12), (24, 13))
    return (15, 12), (20, 15), 'MAN_1', (
        'We used to count visitors to the pool. Then we found a set of prints with no matching tracks out!')


def peak(g):
    g.cliff(4, 4, 9, 5)
    g.cliff(16, 3, 12, 6)
    g.cliff(4, 15, 6, 6)
    g.cliff(20, 18, 8, 4)
    g.path((0, 11), (16, 11), (16, 15), (31, 15))
    g.path((13, 25), (13, 15), (16, 15))
    g.rectangle(12, 10, 9, 4, PLANKS)
    g.cluster(ROCK, (3, 13), (4, 13), (8, 9), (18, 17), (24, 11), (25, 12), (7, 22))
    g.foliage(((14, 5), (15, 18), (17, 19), (26, 11)))
    return (11, 13), (19, 11), 'HIKER', (
        'On a clear day you can count the turns in the trail down to the savannah from this deck.')


def rocky_beach(g):
    g.rectangle(3, 4, 26, 18, SAND)
    g.cliff(4, 3, 7, 5)
    g.pool(16, 9, 12, 12)
    g.cluster(REEF, (17, 11), (18, 11), (19, 12), (25, 11), (26, 12),
              (22, 17), (23, 17), (20, 18), (21, 18), (17, 19))
    g.cluster(ROCK, (5, 14), (6, 13), (8, 15), (6, 16), (7, 17), (9, 20),
              (15, 5), (16, 6), (24, 5), (25, 5), (25, 6))
    g.path((0, 10), (12, 10), (12, 25))
    g.path((20, 0), (20, 7), (12, 7), (12, 10))
    g.path((14, 14), (23, 14), surface=PLANKS)
    return (10, 12), (20, 13), 'FISHERMAN', (
        'I know every stone in this inlet. That one on the left has been getting closer all afternoon.')


def forest(g):
    g.grove(4, 4, 2, 3)
    g.foliage(((8, 5), (8, 9), (10, 4)))
    g.grove(12, 3, 3, 2)
    g.grove(23, 3, 3, 2)
    g.grove(21, 14, 3, 2)
    g.foliage(((27, 15), (27, 19), (22, 20)))
    g.grove(4, 17, 2, 2)
    g.foliage(((8, 16), (8, 20)))
    g.paddock(13, 9, 3, 4, GRASSES)
    g.paddock(16, 17, 5, 5, GRASSES)
    g.path((0, 14), (17, 14), (17, 11), (31, 11))
    g.path((13, 25), (13, 14))
    g.path((21, 0), (21, 7), (19, 7), (19, 11))
    g.cluster(FLOWERS, (11, 17), (15, 15), (21, 9), (24, 13), (25, 21), (26, 21))
    return (15, 16), (19, 15), 'BUG_CATCHER', (
        'The first thing I look for is a half-eaten leaf. Then I check the branch above it.')


def wetland(g):
    g.pool(17, 4, 10, 12)
    g.pool(4, 14, 9, 7)
    g.paddock(5, 4, 5, 5, GRASSES)
    g.foliage(((3, 5), (14, 3), (5, 21), (23, 18), (25, 19), (27, 16)))
    g.path((12, 0), (12, 11), (0, 11))
    g.path((18, 25), (18, 18), (14, 18), (14, 11), (12, 11))
    g.path((14, 11), (22, 11), (22, 8), surface=PLANKS)
    g.path((14, 16), (9, 16), (9, 18), surface=PLANKS)
    g.cluster(FLOWERS, (16, 20), (21, 19), (21, 20), (23, 21), (15, 6))
    return (10, 9), (22, 9), 'SCIENTIST_1', (
        'The pool to the west dries up first. I take a sample from each side before the rains return.')


def marshland(g):
    g.pool(4, 5, 5, 12)
    g.pool(16, 5, 11, 5)
    g.pool(8, 17, 9, 5)
    g.paddock(23, 17, 5, 5, GRASSES)
    g.path((11, 0), (11, 13), (18, 13), (18, 14), (31, 14))
    g.path((21, 25), (21, 14))
    g.path((12, 13), (12, 19), surface=PLANKS)
    g.path((15, 14), (15, 7), (19, 7), surface=PLANKS)
    g.foliage(((13, 3), (25, 10), (3, 19), (5, 20), (26, 18)))
    return (19, 16), (6, 19), 'FISHERMAN', (
        'Some mornings I can stand right here and hear three different calls. One from each pool.')


def desert(g):
    g.rectangle(2, 3, 28, 20, SAND)
    g.pool(5, 6, 8, 6)
    g.cliff(19, 4, 9, 4, sand=True)
    g.cliff(5, 16, 8, 4, sand=True)
    g.path((31, 11), (17, 11), (17, 25))
    g.foliage(((4, 3), (13, 8), (7, 12)))
    g.cluster(FLOWERS, (7, 5), (8, 5), (9, 4), (12, 12))
    g.paddock(23, 16, 5, 4, GRASSES)
    g.cluster(ROCK, (4, 12), (11, 13), (12, 13), (14, 16), (16, 4), (23, 10),
              (24, 9), (24, 10), (22, 16), (24, 17), (25, 17), (26, 18), (7, 21))
    return (19, 13), (10, 5), 'EXPERT_M', (
        'I tie a strip of cloth to the canteen so I can find it in the sand. The wind erases tracks in minutes.')


def wasteland(g):
    g.rectangle(4, 5, 24, 15, SAND)
    g.cliff(4, 6, 6, 8, sand=True)
    g.cliff(20, 4, 8, 5)
    g.cliff(16, 17, 8, 5)
    g.cluster(ROCK, (5, 16), (6, 15), (8, 17), (12, 5), (13, 7), (14, 6),
              (22, 11), (25, 13), (26, 12), (26, 13), (10, 9), (11, 9), (14, 19))
    g.path((17, 0), (17, 9), (14, 9), (14, 15), (31, 15))
    g.path((14, 15), (11, 15), (11, 25))
    g.paddock(4, 19, 5, 4, GRASSES)
    g.cluster(FLOWERS, (4, 17), (5, 18), (6, 18), (8, 19))
    return (16, 13), (7, 18), 'WOMAN_3', (
        'Just last year this was bare stone. Now look at those flowers pushing through the cracks.')


def mountain(g):
    g.cliff(3, 4, 10, 7)
    g.cliff(17, 3, 11, 5)
    g.cliff(12, 14, 6, 4)
    g.cliff(4, 19, 11, 4)
    g.path((0, 15), (9, 15), (9, 12), (15, 12), (15, 10), (23, 10),
           (23, 17), (20, 17), (20, 25))
    g.pool(24, 19, 4, 3)
    g.cluster(ROCK, (5, 12), (6, 13), (18, 13), (20, 14), (19, 8), (25, 11))
    g.foliage(((15, 4), (25, 13), (27, 14), (16, 19)))
    return (21, 15), (26, 10), 'GENTLEMAN', (
        'I promised myself a rest at each bend in the path. I was tired before the second one.')


def swamp(g):
    g.pool(5, 5, 12, 15)
    g.pool(23, 6, 5, 7)
    g.grove(17, 3, 1, 3)
    g.grove(23, 19, 3, 1)
    g.path((21, 0), (21, 16), (31, 16))
    g.path((20, 16), (12, 16), (12, 10), (8, 10), surface=PLANKS)
    g.cluster(REEF, (7, 7), (8, 7), (9, 6), (7, 15), (8, 16), (14, 8))
    g.cluster(FLOWERS, (18, 20), (19, 19), (25, 14), (21, 21))
    return (19, 14), (9, 10), 'BEAUTY', (
        'Wait for the ripples to fade. When the water is still, you can see the sky under the planks.')


SCENES = dict(Plains=plains, Meadow=meadow, Savannah=savannah, Peak=peak, RockyBeach=rocky_beach,
              Forest=forest, Wetland=wetland, Marshland=marshland, Desert=desert,
              Wasteland=wasteland, Mountain=mountain, Swamp=swamp)


def sign(x, y, script):
    return dict(type='sign', x=x, y=y, elevation=0, script=script,
                player_facing_dir='BG_EVENT_PLAYER_FACING_ANY')


def trailhead(wet, terrain):
    assert len(terrain) == 40*40
    wet['connections'].append(dict(map='MAP_SAFARI_PLAINS', offset=4, direction='up'))
    wet['bg_events'].append(sign(18, 10, 'SafariTrailhead'))
    terrain[10*40+18] = SIGN
    for y in range(11):
        terrain[y*40+19:y*40+22] = [SAND]*3


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    scripts = {}
    trailhead(maps[ENTRANCE], tiles[ENTRANCE])
    for row, line in enumerate(ROWS):
        for col, area in enumerate(line):
            name = 'Safari'+area
            record = new_header(name, maps[ENTRANCE]['region_map_section'], 'MUS_LILYCOVE', outdoor=True)
            record['connections'] = []
            board = [title(area).upper()]
            for direction, dy, dx, label in DIRECTIONS:
                r, c = row+dy, col+dx
                if 0 <= r < len(ROWS) and 0 <= c < len(line):
                    peer = ROWS[r][c]
                    record['connections'].append(dict(map='MAP_'+layout_name('Safari'+peer),
                                                      offset=0, direction=direction))
                    board.append(label+' to '+title(peer))
                elif area == 'Plains' and direction == 'down':
                    record['connections'].append(dict(map=maps[ENTRANCE]['id'], offset=-4, direction='down'))
                    board.append('South to the gate')
            scene = Habitat()
            point, visitor, graphic, dialogue = SCENES[area](scene)
            scene.soften()
            scene.set(*point, SIGN)
            guide, post = name+'_Visitor', name+'_Directions'
            record['bg_events'] = [sign(*point, post)]
            record['object_events'] = [actor(*visitor, graphic, guide)]
            register_layout(record, layouts, by_layout, *SIZE, 'gTileset_General',
                            'gTileset_WesternCity', write, TREES)
            maps[name], sizes[name], tiles[name] = record, SIZE, scene.tiles
            flavor = describe(guide, dialogue)
            visitor = (
                f'{guide}::\n'
                f'    setvar VAR_0x8004, {OWNED.index(name)}\n'
                f'    goto BlackLedgerSafari_HabitatWarden\n'
                f'    end\n'
                f'{guide}_Text:\n'
                + flavor.split(f'{guide}_Text:\n', 1)[1]
            )
            scripts[name] = '\n'.join((name + '_MapScripts::\n    .byte 0\n',
                                        describe(post, '. '.join(board)+'.', sign=True),
                                        visitor))
    scripts['SafariPlains'] += '\n' + describe(
        'SafariTrailhead', 'NORTH TRAIL. Twelve habitats beyond the flowers. Follow the signposts back to the plains to return here.', sign=True)
    return scripts
