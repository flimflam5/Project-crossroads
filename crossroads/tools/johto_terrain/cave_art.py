"""Underground finishes for Black Ledger. All pixel motifs are drawn here.

The four low shades model bedrock and contact shadows, 5..9 are a dry
ramp, abc are the wet bank, and def the local inclusions. Colors key off
the existing rock, water, crystal and ladder sprites in each tileset.
"""

from functools import lru_cache

#                          1      2      3      4      5      6      7      8      9      a      b      c      d      e      f
_RAMPS = {
    'SlowpokeWell': '382838 604040 785048 886050 a07860 b09070 b89878 c8a880 e0c898 405060 608080 80a888 606038 98a850 d0c870',
    'WhirlIslands': '302838 584048 705048 806058 988068 a89078 b8a088 c8b098 e8d0b8 384868 587888 80a8a8 708890 b0d0c8 e0f8d8',
    'MtMortar': '382028 502830 704030 885038 986048 a07050 b08058 c09868 e0b880 503848 705858 888870 985838 d88848 f8c078',
    'CliffCave': '302030 583040 704840 885848 a07858 b08868 c09878 d8b088 e8d0a8 504858 686870 909888 806858 e8c888 f8e0a8',
    'UnionCave': '402818 583828 685040 786050 888068 908870 a09878 a8a888 b8b898 484850 606860 788870 585848 909858 c0c890',
    'DarkCave': '201828 303040 383848 484858 505860 606868 687070 787880 989098 283048 404860 487888 405880 68a8c0 b0e8e8',
    'TohjoFalls': '202838 303848 384850 485860 586870 607878 788880 889888 a8b0a0 304058 406080 609898 387060 78b088 c0e8b0',
    'LedgerSilverCave': '181838 283048 383848 484858 586070 687080 788090 8890a0 a0a8b0 303058 485880 7898c0 8078a8 b8b8d8 e0f0f8',
    'IcePath': '202038 303850 385868 486878 7098b0 90c0d0 a0d0d8 b8e0e8 e0f8f8 284060 387090 88a8b8 687888 788898 c0ffff',
    'FallsDeep': '302838 483840 604840 705848 887058 988060 b09068 c8a878 e0c090 384050 586868 789880 688048 a8b858 e8d878',
    'SilverDeep': '382840 483840 604840 705848 887060 988068 b09078 c8a890 e0c0a8 403858 605870 808898 9870a8 d8a0d8 f0d0e8',
    'LedgerEmbeddedTower': '381830 584038 705050 885858 a88080 c0a098 d0b0a8 e0c8c8 f8e0d8 504860 706880 9098b0 886880 d8b878 f8e8b8',
    'AlphChambers': '302838 504048 705848 886858 987858 b09068 c0a078 d0b888 e0c898 383848 485860 708878 786040 b8a050 d8c870',
    'Hall': '303048 505068 608080 889888 b0c098 c8d098 d0d8a0 d8e0a8 e8e8c8 385058 588088 80a898 a0a898 b8b880 e0d890',
    'Brick': '303048 606858 787070 887858 989058 b8a858 c0b060 c8b868 d8c870 505068 608080 88a8a8 908850 a89850 d8d090',
}
_PALETTES = {k: tuple(v.split()) for k, v in _RAMPS.items()}

# Only known surface blocks in the corresponding primary/secondary pair.
# Use full words so a change to collision, elevation or a new wet/dynamic
# variant never makes an exit, puzzle, sign or ledge into plain ground.
_FLOORS = {
    'SlowpokeWell': (0x3201,),
    'MtMortar': (0x3201,),
    'WhirlIslands': (0x3201,),
    'CliffCave': (0x3201,),
    'UnionCave': (0x3001,),
    'AlphChambers': (0x3201,),
    'DarkCave': (0x320C, 0x320D),
    'TohjoFalls': (0x320C, 0x320D),
    'LedgerSilverCave': (0x320C, 0x320D),
    'IcePath': (0x3215, 0x320D),
    'SilverDeep': (0x3218, 0x3219),
    'FallsDeep': (0x3218, 0x3219),
    'LedgerEmbeddedTower': (0x3333, 0x3321),
    'Hall': (0x3001,),
}
_MAP_FAMILIES = {
    f'{region}_{floor}F': region
    for region, count in (
        ('AlphChambers', 3),
        ('CliffCave', 2),
        ('DarkCave', 3),
        ('IcePath', 4),
        ('LedgerEmbeddedTower', 3),
        ('LedgerSilverCave', 1),
        ('MtMortar', 4),
        ('SlowpokeWell', 2),
        ('TohjoFalls', 1),
        ('UnionCave', 3),
        ('WhirlIslands', 4),
    )
    for floor in range(1, count + 1)
}
_MAP_FAMILIES.update(
    {
        'RuinsOfAlph_HallEntrance': 'Hall',
        'RuinsOfAlph_UndergroundHall': 'Hall',
        'LedgerSilverCave_2F': 'SilverDeep',
        'TohjoFalls_2F': 'FallsDeep',
        'CliffCave_3F': 'LedgerEmbeddedTower',
    }
)
_BRICK_FLOORS = {
    f'RuinsOfAlph_{side}{room}': block
    for side in ('Northwest', 'Southwest')
    for room, block in (('Chamber', 0x3017), ('SecondRoom', 0x3013), ('HiddenRoom', 0x3010))
}
_WALLS = {
    'MtMortar': (0x0610, 0x0611, 0x0622),
    'WhirlIslands': (0x0611,),
    'CliffCave': (0x0610,),
    'AlphChambers': (0x0611,),
    'DarkCave': (0x060E, 0x060F),
    'TohjoFalls': (0x060E, 0x060F),
    'LedgerSilverCave': (0x060E,),
    'IcePath': (0x0617,),
    'SilverDeep': (0x061A, 0x061B),
    'FallsDeep': (0x061A, 0x061B),
}
# Coarse facets, two shadowed joints and a lighter broken cap. Use the
# same silhouette for vertical runs to keep the transition seamless.
_ROCK = (
    '2333332222233333',
    '3355655533356665',
    '3556776665567776',
    '5567665555577655',
    '6665555445566555',
    '6555443444455556',
    '5544433443355544',
    '4444333333344444',
    '3334432223333443',
    '3334322233343433',
    '3233322233433322',
    '2233322333333222',
    '2233222332332222',
    '2222223222222222',
    '1212222222112122',
    '1112111111111111',
)
# Jointed stonework has a visibly raised face even under a dark palette.
_MASONRY = (
    '2222222222222221',
    '7888888888888872',
    '7666666666666652',
    '7655555555555652',
    '7657777777775652',
    '7655555555555652',
    '7666666666666652',
    '6555555555555542',
    '4444444444444431',
    '2333333333333331',
    '3444444444444421',
    '3433333333333421',
    '3433333333333421',
    '3333333333333321',
    '2222222222222221',
    '1111111111111111',
)

# A different aggregate for each formation. Only a few stones per screen
# catch the light. Keep the silhouettes shallow to distinguish these
# inlays from the engine's solid rocks, Strength boulders and pickups.
_INLAYS = {
    'SlowpokeWell': ('...e.....', '..de.d...', '.deddf...', '...de..e.', 'ed.......'),
    'MtMortar': ('..77...e.', '.8eec.d..', '..de4....', '...44..8e', '..7...4dd'),
    'WhirlIslands': ('....8e9..', '..8.9ef8.', '.e..8edf.', '..7..5e4.', '.55...5..'),
    'CliffCave': ('...89....', '..8785.7.', '...54..88', '..5...55.'),
    'UnionCave': ('....88..7', '...9798..', '..87555..', '...54..77', '..7...55.'),
    'DarkCave': ('.....ed..', '...e.fe..', '..dfe.d..', '...ed..7.', '....4.5..'),
    'LedgerSilverCave': ('..e......', '.7.ef....', '...de..fe', '..4d..dd.', '.....5...'),
    'TohjoFalls': ('......e..', '...ede..7', '.7.ded.88', '..5..d.5.', '...e.....'),
    'IcePath': ('..8...f..', '...9.9...', '..7.9.77.', '...975...', '..7..8...'),
    'FallsDeep': ('.7...e...', '...e...9.', '..ed..ef.', '..d..d5..', '....5...7'),
    'SilverDeep': ('..7..ef..', '...efe...', '.eddd..7.', '.5...7.5.'),
}
# Scuffs and loose grit. Coordinates are within a single 8x8 quadrant.
_GRIT = (
    ((1, 4, '57'), (5, 1, '7'), (4, 6, '5')),
    ((3, 2, '8'), (2, 3, '775'), (3, 4, '5'), (6, 6, '7')),
    ((1, 3, '5'), (3, 1, '7'), (5, 4, '77'), (4, 5, '55')),
    ((2, 5, '7'), (4, 4, '7'), (6, 2, '5')),
    ((1, 4, '7'), (2, 3, '75'), (3, 4, '5'), (6, 6, '7')),
    ((4, 4, '7'), (3, 5, '775'), (4, 6, '45'), (1, 1, '5')),
    ((4, 1, '5'), (6, 5, '7')),
    ((1, 6, '7'), (5, 1, '7'), (2, 2, '55'), (3, 3, '7')),
    ((0, 4, '7'), (4, 1, '8'), (4, 2, '775'), (4, 3, '55'), (6, 6, '5')),
    ((2, 1, '7'), (3, 5, '5'), (6, 2, '5')),
)


def _mix(x, y, seed):
    # Repeatable on every Python version, including negative edge inputs.
    n = (x * 0x85EBCA77 + y * 0x9E3779B1 + seed * 0xC2B2AE3D) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 0x7FEB352D) & 0xFFFFFFFF
    n = ((n ^ (n >> 15)) * 0x846CA68B) & 0xFFFFFFFF
    return n ^ (n >> 16)


def _stamp(rows, ox, oy, art):
    for j, row in enumerate(art, oy):
        for i, c in enumerate(row, ox):
            if c != '.':
                rows[j][i] = c


@lru_cache(None)
def _stone(family, variant):
    if family == 'AlphChambers':
        return _MASONRY
    rows = [list(s) for s in _ROCK]
    if variant & 1:
        _stamp(rows, 2, 1, ('....3', '...54', '..54.', '.54..', '34...', '3....'))
    if variant & 2:
        _stamp(rows, 8, 1, ('....5', '...7.', '..8..', '.65..', '54...', '3....'))
    if variant & 4:
        rows = [r[::-1] for r in rows]
    art = tuple(''.join(r) for r in rows)
    if family in ('DarkCave', 'LedgerSilverCave', 'TohjoFalls'):
        return tuple(r.translate(str.maketrans('5678', '456e')) for r in art)
    if family == 'IcePath':
        return tuple(r.translate(str.maketrans('5678', '4579')) for r in art)
    return art


@lru_cache(None)
def _grit(i, path, frozen):
    tile = [['6'] * 8 for _ in range(8)]
    for x, y, dab in _GRIT[i]:
        tile[y][x : x + len(dab)] = dab
    if path:
        shades = str.maketrans('45678', '34dec' if frozen else '34567')
        return tuple(''.join(s).translate(shades) for s in tile)
    return tuple(''.join(s) for s in tile)


def _edge(tile, side, wet, change, frozen):
    # Vertical sides are narrower than the cast shadow below a north wall.
    # Pool edges use a second ramp and a broken reflected highlight.
    rough = (0, 1, 1, 0, 0, 0, 1, 0) if change else (0, 0, 0, 1, 1, 1, 0, 0)
    for t, d in enumerate(rough):
        if side.startswith('~'):
            # Jagged boundary where the hard bed comes through the dust.
            line = (
                ('656', '65', '6', '5', '5', '65', '657', '65')
                if change
                else ('65', '665', '665', '657', '65', '5', '65', '65')
            )[t]
            if frozen:
                line = line.replace('5', 'c')
        elif wet:
            line = ('abcc' if d else 'abc') if t in (2, 3, 6) else ('abb' if d else 'ab')
        elif side == 'n':
            line = '34455' if d else '3455'
        elif side == 's':
            line = '45' if d else '5'
        else:
            line = '445' if d else '45'
        for i, c in enumerate(line):
            x = t if side[-1] in 'ns' else (i if side[-1] == 'w' else 7 - i)
            y = t if side[-1] in 'we' else (i if side[-1] == 'n' else 7 - i)
            tile[y][x] = c


@lru_cache(None)
def _corner(ew, ns, variant, path, frozen):
    # Fixed base under edges to bound the number of 8x8 tiles in VRAM.
    tile = [list(s) for s in _grit(variant * 4 + 3, path, frozen)]
    for edge in (ew, ns):
        if edge:
            _edge(tile, edge.lower(), edge.isupper(), variant, frozen)
    return tuple(''.join(r) for r in tile)


def _bank(block, side, bare):
    if block < 0:
        return ''
    if bare == block:
        return '~' + side
    if block >> 12 == 1:
        return side.upper()
    return side if block & 0xC00 else ''


def _earth(family, path, x, y, at, seed):
    bare = _FLOORS[family][0] if path else None
    n = _bank(at(x, y - 1), 'n', bare)
    s = _bank(at(x, y + 1), 's', bare)
    w = _bank(at(x - 1, y), 'w', bare)
    e = _bank(at(x + 1, y), 'e', bare)
    frozen = family == 'IcePath'
    rows = []
    for j, ns in enumerate((n, s)):
        pair = []
        for i, ew in enumerate((w, e)):
            rand = _mix(x * 2 + i, y * 2 + j, seed)
            if ns or ew:
                q = _corner(ew, ns, rand % 2, path, frozen)
            else:
                q = _grit(rand % len(_GRIT), path, frozen)
            pair.append(q)
        rows.extend(a + b for a, b in zip(*pair))
    if not (n or s or e or w or path) and family in _INLAYS and _mix(x, y, seed) % 5 == 1:
        # A fixed bed keeps each occasional motif to four 8x8 tiles.
        rows = [
            list(a + b) for i in (1, 4) for a, b in zip(_grit(i, False, False), _grit(i + 2, False, False))
        ]
        # The long seams are eroded mineral bands, with individual
        # granules picking up the color of the local outcrops.
        style = _mix(x, y, seed + 47) % 5
        if style == 1:
            _stamp(
                rows,
                1,
                3,
                (
                    '...........7..',
                    '.........775..',
                    '........75....',
                    '.....7755.....',
                    '....75.....7..',
                    '..755....75...',
                    '...5......5...',
                    '..5...........',
                    '55............',
                ),
            )
        elif style == 2:
            _stamp(
                rows,
                1,
                3,
                (
                    '....7........',
                    '...575...77..',
                    '.........885.',
                    '...777..554..',
                    '..78875......',
                    '.55555..7....',
                    '....5...55...',
                    '...7.........',
                ),
            )
        else:
            art = _INLAYS[family]
            if style == 4:
                art = tuple(s[::-1] for s in art)
            _stamp(rows, 1 if style == 3 else 4, 7 if style == 4 else 3, art)
        return tuple(''.join(r) for r in rows)
    return tuple(rows)


@lru_cache(None)
def _flagstone(family, variant, trim):
    if family == 'Brick':
        # Two staggered courses in register with the adjacent glyphs.
        rows = []
        for joint in (7, 15):
            for line in range(8):
                if line == 7:
                    row = list('3' * 16)
                    row[joint] = '2'
                else:
                    row = list(('5' if line in (0, 6) else '6') * 16)
                    row[joint - 1] = row[(joint + 1) % 16] = '5'
                    row[joint] = '3'
                rows.append(row)
        # Subtle wear retains the mortar joints of adjacent carved slabs.
        _stamp(rows, 9, 1, ('77777.', '......', '.....e', '...ee.'))
        _stamp(rows, 1, 9, ('7777777',))
        if variant % 2:
            _stamp(rows, 1, 1, ('77...', '...e.', '....e', '....5', '...55'))
        if variant % 3 == 1:
            _stamp(rows, 7, 9, ('e7...', '.57..', '..557', '...57', '..5..'))
        if variant % 4 == 2:
            _stamp(rows, 10, 11, ('..e.', '.ee5', 'ee55'))
    else:
        rows = [list('6' * 16) for _ in range(16)]
        for j in range(16):
            rows[j][0] = rows[0][j] = '7'
            rows[j][15] = rows[15][j] = '5'
        rows[15][15] = 'd'
        if variant % 2:
            _stamp(rows, 2, 3, ('..7.', '57..', '.5..'))
        if variant % 3:
            _stamp(rows, 8, 9, ('..77.', '.5..7', '....5'))
        if variant % 4 == 1:
            _stamp(rows, 10, 1, ('..d7', '.d7.', 'd57.', '.d7.', '.5..'))
        if variant % 3 == 1:
            _stamp(rows, 1, 11, ('..5.', '.57.', '55..', 'd...'))
        if trim:
            band = ('d555555555555d', '57777777777775')
            _stamp(rows, 1, 1, band + ('57..........75',) * 10 + band[::-1])
    return tuple(''.join(r) for r in rows)


@lru_cache(None)
def _seed(name):
    return sum((i + 1) * ord(c) for i, c in enumerate(name))


def pick(name: str, block: int, x: int, y: int, at):
    """Return (palette, 16 rows of GBA indices) for a recognized surface."""
    seed = _seed(name)
    family = _MAP_FAMILIES.get(name)
    # The note scripts on these walls use the same metatile as bare rock.
    if family in ('AlphChambers', 'MtMortar') and (x, y) == (25, 2):
        return None
    if name in _BRICK_FLOORS:
        if block != _BRICK_FLOORS[name]:
            return None
        # The two second rooms have a script event on otherwise plain stone.
        if block == 0x3013 and (x, y) == (6, 3):
            return None
        family = 'Brick'
        rows = _flagstone(family, _mix(x, y, seed) % 12, False)
    elif block in _WALLS.get(family, ()):
        rows = _stone(family, _mix(x, y, seed) % 8)
    elif block in _FLOORS.get(family, ()):
        if family in ('Hall', 'AlphChambers', 'LedgerEmbeddedTower'):
            trim = block == 0x3321 or any(
                at(u, v) & 0xC00 for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            rows = _flagstone(family, _mix(x, y, seed) % 12, trim)
        else:
            rows = _earth(family, block != _FLOORS[family][0], x, y, at, seed)
    else:
        return None
    return _PALETTES[family], rows


# These 13 sign events previously drew as unmarked dirt, a boulder or
# a cliff. Match the individual script as well as its placement so new
# puzzle events or moved props can never acquire a sign automatically.
_NOTICES = {
    'SlowpokeWell_1F': (0x0603, 18, 17, 'BLForest_WellUpperPost'),
    'SlowpokeWell_2F': (0x0603, 8, 15, 'BLForest_WellLowerPost'),
    **{f'AlphChambers_{i}F': (0x0611, 25, 2, f'Johto_AlphChambers_{i}F_Notes') for i in range(1, 4)},
    **{f'MtMortar_{i}F': (0x0611, 25, 2, f'BlMortar_{i}Note') for i in range(1, 5)},
    **{f'WhirlIslands_{i}F': (0x0609, 25, 2, f'Coast_WhirlIslands_{i}F_Notice0') for i in range(1, 5)},
}
_PLAQUE = (
    '.111111111111.',
    '15555555555551',
    '14999999999931',
    '14944444444931',
    '14999999999931',
    '14933399333931',
    '14999999999931',
    '14884444488831',
    '12777777777721',
    '.111111111111.',
)


def notice(name, block, x, y, event):
    """Render a confirmed, stationary bg sign, preserving the source block."""
    if event.get('type') != 'sign' or (event.get('x'), event.get('y')) != (x, y):
        return None
    if (block, x, y, event.get('script')) != _NOTICES.get(name):
        return None
    family = _MAP_FAMILIES[name]
    if family == 'SlowpokeWell':
        # Freestanding timber post on the dry shore.
        rows = [
            list(a + b) for i in (3, 5) for a, b in zip(_grit(i, False, False), _grit(i + 2, False, False))
        ]
        _stamp(rows, 4, 10, ('..1741..', '..1741..', '..1741..', '.417414.', '45111145'))
        _stamp(rows, 1, 1, _PLAQUE)
    else:
        rows = [list(s) for s in _stone(family, 1)]
        _stamp(rows, 1, 3, _PLAQUE)
    return _PALETTES[family], tuple(''.join(s) for s in rows)
