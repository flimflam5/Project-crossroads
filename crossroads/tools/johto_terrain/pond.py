"""Two reed-fringed outcrops on the fixed solid cells of Route 38's pond."""

from functools import lru_cache

# Water, stone, moss and sunlit reeds. Water and meadow match Route 38.
STONE = tuple("5068d0 4058b8 88c0e0 384050 585860 787878 989890 b8b8a0 e0d8b0".split())
SOLID = ((0x05D4, 0x05D5), (0x05DC, 0x05DD), (0x07E8, 0x07E9))

# Staggered ledges, with a warm upper face and a cool split in the rock.
BOULDER = (
    '       444444        ',
    '     4488888844      ',
    '   4489998888774     ',
    '  489998888877774    ',
    ' 48998888888777764   ',
    ' 48788888777777664   ',
    '4877887776677766664  ',
    '4787777767776666654  ',
    '47777766776665565554 ',
    '46777666866655565554 ',
    '45666666665556655554 ',
    '4566655666555555554  ',
    ' 45556655555554444   ',
    '  444555554444       ',
    '     44444           ',
)
PEBBLE = (
    '   4444   ',
    ' 4899984  ',
    '478888774 ',
    '477776664 ',
    '4676666554',
    '456555554 ',
    ' 4444444  ',
)
REEDS = (
    '     9      ',
    '  9  f      ',
    '  f  f  9   ',
    '  f  a  f   ',
    '  a  b  f   ',
    '  b  b  a  e',
    'e b  b  b e ',
    ' e b e ab c ',
    ' c b eea c a',
    '  cacce acb ',
    '  abcbacba  ',
    '   aaaaaa   ',
)


@lru_cache(None)
def outcrop(east):
    rows = []
    for y in range(48):
        row = []
        for x in range(32):
            shore = min(x, y, 31 - x if not east else 48)
            d = shore - (1, 2, 2, 1, 1, 1, 2, 2)[(x + y) % 8]
            if y > 42:
                d += y - 42
            color = '12abbccd'[min(d + 2, 7)]
            if d == -1 and (x + 7 * y) % 13 in (0, 1, 2):
                color = '3'
            row.append(color)
        rows.append(row)

    def stamp(art, x, y, flip=False):
        for j, line in enumerate(art):
            for i, c in enumerate(line[::-1] if flip else line):
                if c != ' ':
                    rows[y + j][x + i] = c

    if east:
        stamp(PEBBLE, 16, 3)
        stamp(REEDS, 5, 1)
        stamp(BOULDER, 8, 10, True)
        stamp(PEBBLE, 2, 19)
        stamp(BOULDER, 3, 27)
        stamp(REEDS, 19, 20, True)
        stamp(PEBBLE, 18, 36)
        stamp(REEDS, 3, 34)
    else:
        stamp(PEBBLE, 5, 3)
        stamp(REEDS, 15, 1, True)
        stamp(BOULDER, 3, 9)
        stamp(PEBBLE, 19, 17)
        stamp(REEDS, 4, 19)
        stamp(BOULDER, 9, 25)
        stamp(PEBBLE, 4, 36, True)
        stamp(REEDS, 15, 33, True)
    return tuple(''.join(row) for row in rows)


def pick(block, x, y, meadow):
    if y not in (5, 6, 7) or x not in (17, 18, 21, 22):
        return None
    u, v = (x - 17) % 4, y - 5
    assert block == SOLID[v][u], ('Route 38 pond footprint changed', x, y)
    image = outcrop(x >= 21)
    palette = STONE + meadow[:4] + (meadow[5], 'e8b858')
    return 'outcrop', palette, tuple(row[16 * u : 16 * u + 16] for row in image[16 * v : 16 * v + 16])
