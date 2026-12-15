"""Black Ledger outdoor materials. Pixel patterns are authored here in GBA ink order.

Each bank has six plant shades, five mineral shades and a local accent ramp.
The accents are sparse enough that collectible and encounter tiles stand out.
"""

from functools import lru_cache
from . import hedge_art, pond

# Common routes are grouped by the landscape they actually pass through.
DISTRICT = {
    'port': ('OlivineCity', 'OlivineCity_Lighthouse_Balcony', 'OlivineCity_PortQuay'),
    'orchard': ('NewBarkTown', 29, 30, 31, 'CherrygroveCity'),
    'violet': ('VioletCity', 32, 36, 37),
    'rain': (33,),
    'kiln': ('AzaleaTown',),
    'cedar': ('IlexForest', 'SafariForest'),
    'capital': ('GoldenrodCity',),
    'garden': (34, 35, 'NationalPark', 'JohtoAthleticGrounds', 'FrontierCourtGardens'),
    'pasture': (38, 39, 'SafariPlains', 'SafariMeadow'),
    'shrine': ('EcruteakCity', 'BellchimeTrail'),
    'lake': ('MahoganyTown', 'LakeOfRage', 43),
    'ridge': ('BlackthornCity', 42, 44, 45, 46, 'LedgerSilverRidge', 'SafariPeak', 'SafariMountain'),
    'ocean': ('CianwoodCity', 40, 41, 'FrontierPromenade', 'SafariRockyBeach'),
    'cliff': (47, 48, 'SafariZoneGate'),
    'marsh': ('SafariSwamp', 'SafariWetlands', 'SafariWetland', 'SafariMarshland'),
    'scrub': ('SafariWasteland', 'SafariDesert', 'SafariSavannah'),
    'ruins': ('RuinsOfAlph', 'RuinsOfAlph_NorthwestPocket', 'RuinsOfAlph_SouthwestPocket'),
    'snow': ('LedgerSilverSummit',),
}
REGION = {
    f'JohtoRoute{n}' if isinstance(n, int) else n: key for key, names in DISTRICT.items() for n in names
}
PALETTE = {
    'port': '286868 409880 58b098 70c0a0 90d0a8 b0e8b8 687898 8898b0 a8b8c8 c8d0d8 e0e8e8 487898 58a8b8 a8e0d8 fff8d8',
    'orchard': '306840 489858 60b088 70c8a0 90d8a0 b8e8a8 987858 b89060 d0a870 e0c888 f8e0a0 b85868 e88088 ffb0b0 fff8e0',
    'violet': '306858 489868 60b080 70c898 90d8a0 b0e8b0 887868 a09070 b8a880 d0c090 e8d8a8 6850a0 9078c8 c8a8e8 fff8f0',
    'rain': '205858 388070 489880 60b090 78c098 98d8b0 487070 608888 789898 90b0a8 a8c8b0 487888 78a8b8 b0d8d8 e0f8e8',
    'kiln': '386048 508858 60b088 70c0a0 88d0a0 b0e8a0 905048 a86048 c07858 d89068 f0b880 b04848 e87058 f8a858 fff8c0',
    'cedar': '184838 206048 307858 408868 589870 88b888 486048 687050 888860 a8a070 c0b880 985838 c88040 e8b048 ffe898',
    'capital': '386858 509868 70b078 88c888 a0d890 c8e8b0 886050 a07860 b89068 d0b080 e8d0a0 b86838 e0a040 f8d878 fff8d8',
    'garden': '306048 409860 60b078 80c888 98d888 b8e898 907060 b08870 c8a880 e0c090 f8e0b0 b84858 d85860 f09890 fff0c8',
    'pasture': '306848 489858 60b878 78c890 98d898 b8e898 886848 a88860 c8a870 e0c888 f0e0a0 d08830 f0b038 f8d858 fff8d0',
    'shrine': '904838 b85830 d87030 e89038 f8b048 f8d870 586868 708078 889888 a0a888 c0c8a8 a83828 d84820 f87828 ffe090',
    'lake': '285858 408070 509880 68b088 88c090 a0d8a0 705858 886860 a88870 c0a080 e0b898 983830 d05838 f08840 ffd080',
    'ridge': '304858 406868 589880 70b090 88c098 a8d0a0 605868 786878 908088 a89890 c8b8a0 784858 986068 c88878 f8d098',
    'ocean': '206860 389878 50b890 70c898 98d8a8 b8e8b0 a08058 b8a068 d0b880 e8d098 f8e8b8 c87860 e8a078 f8c098 fff8d0',
    'cliff': '285848 408858 58a868 78c080 98d888 b8e898 785860 986858 b88060 d0a078 e8c090 b84840 d86840 f8a040 fff0b8',
    'marsh': '185850 287868 388870 58a078 70b080 98c898 586048 807050 988860 b8a878 d8c090 805080 a070b8 d0a0d8 fff0e8',
    'scrub': '686030 889048 a8b058 c0c068 d8d080 e8e0a0 906038 b87848 d89858 e8b870 f8d898 983838 c85838 f08048 ffe8a0',
    'ruins': '586048 788060 989870 b0a880 c8c098 d8d0a0 705848 887050 a89068 c0b080 d8c898 806048 a07840 c89858 f8e0a8',
    'snow': '6880a0 8098b0 a0b8d0 c8d8e8 d8e8f0 f8f8f8 384060 485878 606888 708098 8898b8 586898 8098b8 98c8d8 f0f8f8',
}
PALETTE = {key: tuple(colors.split()) for key, colors in PALETTE.items()}
# Lavender-cut flagstones use the city's spare fifth bank. The neighboring
# meadows retain the earth ramp so their dirt trail doesn't turn purple.
VIOLET = PALETTE['violet'][:6] + tuple('686078 888098 a098b0 bab0c8 d8d0dc'.split()) + PALETTE['violet'][11:]
# The canopy, grass and street use separate palettes when the bank permits.
TREE = {
    'ridge': 'highland',
    'snow': 'highland',
    'port': 'coast',
    'ocean': 'coast',
    'lake': 'highland',
    'rain': 'forest',
    'cedar': 'forest',
    'marsh': 'forest',
    'cliff': 'coast',
}
STREET = {
    'port': '607088 8090a0 a8b8c0 c8d0d8 e8f0f0',
    'capital': '887068 a08878 c0a890 d8c8a8 f0e0c8',
    'lake': '685858 806860 a08878 b8a090 d0b8a0',
    'ocean': '587890 7898a8 98b0b8 b8c8c8 d8e0d8',
    'ridge': '504858 686070 887888 a09098 b8a8a8',
    'garden': '807070 988880 b8a898 d0c8b0 e8e0c8',
}
DENSE = {'OlivineCity', 'EcruteakCity', 'VioletCity'}
COMPACT = {'JohtoRoute32', 'JohtoRoute37', 'JohtoRoute38', 'JohtoRoute39', 'JohtoRoute40', 'JohtoRoute42'}
HNS = {'CherrygroveCity', *(f'JohtoRoute{r}' for r in (29, 30, 31, 36, 37, 46))}
MOUNTAIN = {'JohtoRoute44', 'JohtoRoute45', 'LedgerSilverRidge'}
DRY = (0x3119, 0x3120, 0x3121, 0x3122, 0x3129)
BANKS = {
    'OlivineCity_Lighthouse_Balcony': {0x325D: 'pave'},
    'OlivineCity_PortQuay': {0x3203: 'deck'},
    'BellchimeTrail': {0x32C1: 'leaf', 0x32BF: 'pave'},
    'RuinsOfAlph': {0x301B: 'dust', 0x3020: 'slab'},
    'LedgerSilverSummit': {0x3269: 'snow', 0x3216: 'frozen'},
}


@lru_cache(None)
def surface(n, block):
    if n in BANKS:
        return BANKS[n].get(block)
    if n.startswith('RuinsOfAlph_'):
        return 'dust' if block == 0x3036 else None
    if block == 0x3001:
        return 'grass'
    if block == 0x31FF:
        return 'links'
    if n == 'NewBarkTown' and block in (
        0x3200,
        0x3201,
        0x3203,
        0x3204,
        0x3205,
        0x3206,
        0x3207,
        0x3208,
        0x3209,
    ):
        return 'dust'
    if n == 'JohtoRoute33' and block in (0x3237, 0x3238, 0x3239, 0x323A, 0x323B, 0x323C):
        return 'dust'
    if n == 'JohtoRoute33' and block in (0x3202, 0x3248, 0x3249, 0x324A):
        return 'brick'
    if block == 0x3119 and n in ('EcruteakCity', 'JohtoRoute42'):
        return None  # gate threshold, not General's dry path
    if n == 'BlackthornCity' and block == 0x3121:
        return 'pave'
    if block in DRY or (n == 'JohtoRoute42' and block == 0x30A8):
        return 'dust'
    if block == 0x3124:
        return 'beach'
    if n in HNS:
        if block in (0x3200, 0x3201, 0x3207, 0x3208, 0x33C0, 0x33C1, 0x33C2, 0x33C3):
            return 'grass'
        if block in (0x33C8, 0x3255):
            return 'dust'
        return None
    if n in MOUNTAIN:
        return {0x3200: 'grass', 0x3201: 'grass', 0x3202: 'dust'}.get(block)
    if n == 'JohtoRoute32':
        if block in (0x3101, 0x3102, 0x3103, 0x3104):
            return 'grass'
        if block == 0x3105:
            return 'dust'
    if n == 'JohtoRoute33' and block in (0x3200, 0x3201, 0x3205):
        return 'rain'
    if n == 'GoldenrodCity' and block == 0x33FC:
        return 'pave'
    if (n, block) in (('VioletCity', 0x32AD), ('EcruteakCity', 0x32F4)):
        return 'pave'
    if block == 0x3202:
        if n.startswith('JohtoRoute') or n in ('IlexForest', 'SafariZoneGate'):
            return 'dust'
        return 'brick' if n in ('AzaleaTown', 'GoldenrodCity') else 'pave'
    return None


def seed(x, y):
    k = ((x + 13) * 0x9E3779B9 + (y + 11) * 0x5BD1E995) & 0xFFFFFFFF
    k = ((k ^ (k >> 16)) * 0x7FEB352D) & 0xFFFFFFFF
    return k ^ (k >> 15)


# Each group is one 8px character. Break up continuous planes with small
# clumps; never scatter single high-contrast pixels across an entire route.
TURF = (
    '44444444 44444444 44444444 44444444 44444444 44444444 44444444 44444444',
    '44444444 44444444 44444344 44443444 44444444 44444444 44444444 44444444',
    '44444444 44444444 44444444 44444444 44544444 45444444 44444444 44444444',
    '44444444 44444544 44445444 44444444 44444444 44444444 44334444 44444444',
    '44444444 44444444 44444444 44444444 44444444 44444444 44444444 44444444',
    '44444444 44444444 44444444 44444444 44444444 44444444 44444444 44444444',
)
MOTIF = {
    'tuft': '44444444 44444444 44445444 44545444 44543454 44423344 44444444 44444444',
    'bud': '44444444 44444444 444ee444 44efde44 444dc444 44523454 44321234 44444444',
    'daisy': '44444444 444ff444 445de444 44423444 44444444 44444ff4 44445de4 44444234',
    'herb': '44444444 44444444 44464444 46453454 44533454 44532334 44322244 44444444',
    'fern': '44444444 44444554 44445334 46453444 45323354 44325334 43222444 44444444',
    'leaf': '44444444 44444e44 444ded44 44eddc44 44ddc244 4c222444 44444444 44444444',
    'dew': '44444444 44444444 44444444 44444444 444ffe44 444dd444 44444444 44444444',
    'flint': '44444444 44444444 44ba9444 44987444 443334b4 44444484 44444444 44444444',
    'frost': '44444444 44444444 44446444 44456544 44446444 44444444 44444444 44444444',
    'fan': '44444444 4444e444 44ded4d4 44dedde4 44dcdc44 44cc2244 4c444444 44444444',
}
ACCENT = {
    'cedar': 'fern',
    'ridge': 'flint',
    'shrine': 'fan',
    'lake': 'leaf',
    'scrub': 'herb',
    'rain': 'dew',
    'marsh': 'herb',
    'snow': 'frost',
    'pasture': 'daisy',
}
DIRT = (
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aa9aaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaabaa aaabaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaa99aa aaaaaaaa aaaaaaaa',
)
STONE = 'aaaaaaaa aaaaaaaa aaabaaaa aaba9aaa aa98aaaa aaaaaaba aaaaaa9a aaaaaaaa'
SHELL = 'aaaaaaaa aaaaaaaa aaafefaa aafefefa aaeddeda aaa9c9aa aaaaaaaa aaaaaaaa'
RIPPLE = 'aaaaaaaa aaaaaaaa aaaa9aaa aa99aaaa aaaaaabb abbbbaaa aaaaaaaa aaaaaaaa'
SNOW = '44444444 44444444 33344444 44433333 55544444 44455554 44444444 44444444'
PLANK = '77777777 bbbbbbbb aaaaaaaa aaa999aa aaaaaaaa 99aaaaaa aaaaaaaa 99999999'
GRATE = '77777777 8b8b8b8b 87878787 87878787 87878787 87878787 88888888 bbbbbbbb'


def flip(rows, u, v):
    return tuple(line[::-1] if u else line for line in (rows[::-1] if v else rows))


@lru_cache(None)
def verge(side, top, beach, grain):
    # Construct one quarter of a worn edge then mirror it at the other end.
    rows = []
    for j in range(8):
        line = ''
        for i in range(8):
            a = i - (2, 1, 1, 2, 3, 2, 1, 1)[j] if side else 10
            b = j - (2, 2, 1, 0, 1, 1, 2, 2)[i] if top else 10
            d = min(a, b)
            ink = (
                ('8' if d < 0 else '9' if d == 0 else 'b' if d == 1 else 'a')
                if beach
                else ('4' if d < -1 else '3' if d == -1 else '8' if d == 0 else '9' if d == 1 else 'a')
            )
            if grain and d >= 3 and (i, j) in ((5, 3), (6, 4)):
                ink = '9'
            line += ink
        rows.append(line)
    return tuple(rows)


@lru_cache(None)
def pavement(kind, side, top, u, v, variant):
    # Stagger joints across the two courses, a narrow dressed kerb facing
    # the lawn, and a darker contact line at the foot of each stone.
    rows = []
    for y in range(8):
        line = ''
        for x in range(8):
            dx, dy = (7 - x if u else x), (7 - y if v else y)
            if kind == 'brick':
                i, j = (x + u * 8 + (y // 4) * 8 + v * 8) % 16, y % 4
                ink = '8' if j == 3 or i == 0 else ('b' if j == 0 and 0 < i < 6 else 'a')
            else:
                i, j = (x + u * 8 + v * 8) % 16, y
                ink = '8' if j == 7 or i == 0 else 'b' if j == 0 else '9' if j == 6 or i == 15 else 'a'
            if variant and ink == 'a' and (x, y) in ((4, 2), (3, 3), (4, 3)):
                ink = '9'
            if side and dx < 3:
                ink = '789'[dx] if dy == 0 else '8ba'[dx]
            if top and dy < 3:
                ink = '789'[dy] if dx == 0 else '8ba'[dy]
            line += ink
        rows.append(line)
    return tuple(rows)


SHALE = (
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaabaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaa99aa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa 9aaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaabbaa aaab99aa aa988aaa 99aaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaabaa aabaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa aaaaaaaa',
    'aaaaaaaa aaaa9baa aaaa89aa aa889aaa 998aaaaa aa98aaaa aaa8aaaa aaa9aaaa',
)


@lru_cache(None)
def frost_edge(side, top):
    rows = []
    for j in range(8):
        line = ''
        for i in range(8):
            a = i - (1, 1, 0, 1, 2, 2, 2, 3)[j] if side else 10
            b = j - (2, 2, 2, 1, 1, 1, 0, 0)[i] if top else 10
            depth = min(a, b)
            line += (
                '4' if depth < 0 else '3' if depth == 0 else '2' if depth == 1 else '9' if depth == 2 else 'a'
            )
        rows.append(line)
    return tuple(rows)


# Mirrored corner stones at major crossings. One 8x8 character per bank.
INLAYS = {
    'GoldenrodCity': (
        ((30, 9), (29, 26), (30, 36)),
        '8bbbbbbb baaaaaae baaaaade baaaadd9 baaad99a baad99ae bade9aed bed9aede',
    ),
    'VioletCity': (
        ((39, 15), (39, 25), (39, 42), (43, 57)),
        '8bbbbbbb baa99999 ba9baaa9 b9baaaa9 b9aa9ba9 b9aaab99 b9aaa9ba b99999aa',
    ),
    'AzaleaTown': (((24, 21),), '88888888 8bbbbbba 8baaaa9a 8baaa9ab 8baa9aba 8ba9abaa 8b9abaaa 8aabaaaa'),
    'OlivineCity': (
        ((23, 12), (23, 24), (23, 33), (35, 34), (12, 36)),
        '8bbbbbbb baaaaa99 baaa99bb baa9baaa ba9baaaa ba9baaa9 b9baaa9b b9baa9ba',
    ),
    'EcruteakCity': (
        ((21, 24), (35, 28), (17, 39), (40, 39)),
        '8bbbbbbb baa99999 ba9baaaa b9baaaaa b9aa9aaa b9aaa9ab b9aaaaba b9aaabaa',
    ),
    'BlackthornCity': (
        ((25, 24),),
        '88888888 8aaaaaab 8aaaaab9 8aaaab99 8aaab99a 8aab99aa 8ab99aaa 8b99aaaa',
    ),
    'MahoganyTown': (
        ((24, 12), (24, 21), (34, 35)),
        '8bbbbbbb b9999999 b9baaaaa b9a9aaaa b9aa9baa b9aaa9ba b9aaaaba b9aaaaab',
    ),
    'CianwoodCity': (((27, 31),), '8bbbbbbb baaaaa99 baaa99bb baa9baaa ba9baaaa ba9baaa9 b9baaa9b b9baa9ba'),
    'NationalPark': (((20, 32),), '8bbbbbbb baa99999 ba9baaa9 b9baaaa9 b9aa9ba9 b9aaab99 b9aaa9ba b99999aa'),
}


@lru_cache(None)
def bank_edge(side, top, dirt):
    # A few pixels of soil and sedge on dry land; never touch Surf or waves.
    rows = []
    for j in range(8):
        line = ''
        for i in range(8):
            a = i - (0, 0, 1, 0, 0, 1, 1, 0)[j] if side else 10
            b = j - (0, 0, 1, 1, 0, 0, 1, 1)[i] if top else 10
            d = min(a, b)
            line += (
                '7'
                if d <= 0
                else (
                    '8'
                    if d == 1
                    else '9' if d == 2 else 'a' if dirt else '2' if d == 3 else '3' if d == 4 else '4'
                )
            )
        rows.append(line)
    return tuple(rows)


def quarter(n, kind, x, y, u, v, at):
    district = REGION[n]
    k = seed(2 * x + u, 2 * y + v)
    left = at(x + 2 * u - 1, y)
    above = at(x, y + 2 * v - 1)
    a, b = surface(n, left), surface(n, above)
    if kind in ('brick', 'pave') and n in INLAYS and (x, y) in INLAYS[n][0]:
        return flip(tuple(INLAYS[n][1].split()), u, v)
    if kind in ('grass', 'dust') and n not in DENSE and n != 'GoldenrodCity':
        lwater = left == 0x1170
        twater = above == 0x1170
        if lwater or twater:
            return flip(bank_edge(lwater, twater, kind == 'dust'), u, v)
    if kind in ('grass', 'leaf', 'rain', 'snow'):
        if (k % 35 == 0 or (seed(x // 3, y // 2) % 8 == 1 and k % 6 == 1)) or (kind == 'leaf' and k % 4 == 0):
            art = MOTIF[ACCENT.get(district, 'bud')]
        elif k % 11 == 1:
            art = SNOW if kind == 'snow' else MOTIF['tuft']
        elif kind == 'grass' and district in ('cedar', 'marsh') and k % 5 == 1:
            art = MOTIF['herb']
        else:
            art = TURF[k % len(TURF)]
        if not v and above >= 0 and above & 0xC00 and kind != 'snow' and n not in DENSE:
            art = '22222222 33323332 34343343 44444444 44444444 44444444 44444444 44444444'
        return tuple(art.split())
    if kind in ('beach', 'dust'):
        beach = kind == 'beach'
        side = left >> 12 == 1 if beach else a in ('grass', 'rain')
        top = above >> 12 == 1 if beach else b in ('grass', 'rain')
        if side or top:
            return flip(verge(side, top, beach, k % 5 == 0), u, v)
        if beach and k % 39 == 1:
            return tuple(SHELL.split())
        if beach and k % 11 == 3:
            return tuple(RIPPLE.split())
        return tuple((STONE if k % 23 == 7 else DIRT[k % len(DIRT)]).split())
    if kind == 'deck':
        art = PLANK.split()
        if (2 * x + u + 3 * v) % 6 == 1:
            art = [s[:1] + ('8' if i in (2, 5) else s[1]) + '8' + s[3:] for i, s in enumerate(art)]
        return tuple(art)
    if kind == 'frozen':
        # Wind-scoured blue shale, with fault lines showing through the snow.
        if a == 'snow' or b == 'snow':
            return flip(frost_edge(a == 'snow', b == 'snow'), u, v)
        return tuple(SHALE[(k % 9) % len(SHALE)].split())
    if kind == 'links':
        return pavement(kind, False, False, u, v, False)
    if n in DENSE:
        return pavement(kind, False, False, u, v, k % 9 == 1)
    if n == 'GoldenrodCity' and a == 'grass' and not v and y % 6 == 1:
        return tuple(GRATE.split())
    return pavement(kind, a == 'grass', b == 'grass', u, v, k % 9 == 1 and n != 'GoldenrodCity')


def pick(n, block, x, y, at, has):
    d = REGION[n]
    if n == 'JohtoRoute38' and (outcrop := pond.pick(block, x, y, PALETTE[d])):
        return outcrop
    if has(x, y):
        draw = hedge_art.compact if n in DENSE or n in COMPACT else hedge_art.hedge
        tree = 'grove' if n.startswith('Safari') else TREE.get(d, 'grove')
        return 'hedge', hedge_art.PALETTES[tree], draw(x, y, has)
    kind = surface(n, block)
    if not kind:
        return None
    pal = VIOLET if n == 'VioletCity' else PALETTE[d]
    if n == 'JohtoRoute33' and kind == 'brick':
        pal = PALETTE['kiln']
    if kind == 'pave' and d in STREET and d not in ('lake', 'garden'):
        pal = pal[:6] + tuple(STREET[d].split()) + pal[11:]
    rows = []
    for v in (0, 1):
        lhs, rhs = (quarter(n, kind, x, y, u, v, at) for u in (0, 1))
        rows.extend(a + b for a, b in zip(lhs, rhs))
    return kind, pal, tuple(rows)
