"""Original canopy clusters. Each occupied cell has exactly one solid footprint."""

# Understory, stacked leaf ramps, bark and petals. Index zero stays transparent.
PALETTES = {
    'grove': '183040 204840 286048 307850 409050 50a848 68b850 80c858 98d860 b8e878 e0f898 604038 986040 f08868 fff8c8',
    'highland': '182838 203848 284858 285858 306860 387860 488858 589858 78b068 98c880 c0e898 503848 805848 e07858 fff0b8',
    'coast': '183840 185050 206858 208060 289860 30a858 48b858 68c858 88d860 a8e878 d8f898 584038 986040 f09858 fff0a8',
    'forest': '102038 183848 204850 205850 206858 307858 408858 509850 68b058 90c860 b8e878 483038 805040 b8e8d8 f0f8f0',
    'autumn': '302838 503040 703840 904038 a85038 c06030 d87830 e89038 f8a840 f8c858 ffe090 504038 885038 f09058 fff0b8',
}
PALETTES = {name: tuple(words.split()) for name, words in PALETTES.items()}


# A round deciduous bough, a rising spray and a little shelf of leaves.
_ROUND = (
    '    4444    ',
    '  4455444   ',
    ' 454443334  ',
    '44433234444 ',
    '343322343333',
    '332213322332',
    ' 2223211222 ',
    ' 112211111  ',
    '   11       ',
)
_SPRAY = (
    '    4 444   ',
    '   4544544  ',
    '  444244334 ',
    ' 44332333344',
    ' 33222343234',
    '332232344222',
    '23212223321 ',
    ' 212211211  ',
    '  11   1    ',
)
_LOBE = (
    '   4443  ',
    ' 4544334 ',
    '444332344',
    '323322332',
    '33222122 ',
    ' 211211  ',
    '  1      ',
)
_LEAF = (
    '  43 ',
    '44434',
    '33223',
    ' 221 ',
    '  1  ',
)


def _canopy(w, h, variant):
    out = [list('2' * w) for _ in range(h)]

    def stamp(art, x, y, lift=0, mirror=False):
        for dy, line in enumerate(art):
            for dx, c in enumerate(line[::-1] if mirror else line):
                px, py = x + dx, y + dy
                if c != ' ' and 0 <= px < w and 0 <= py < h:
                    out[py][px] = c if not lift else format(int(c, 16) + lift, 'x')

    # Ground, a broken shadow under the skirt and outlying shoots. The
    # corner pixels wrap into neighbouring crowns without a straight seam.
    for y in range(h):
        for x in range(w):
            d = min(x, w - x - 1)
            base = h - y - 1
            if d < 6 or base < 2 or y < 2:
                out[y][x] = '4'
            if y < 4 and d + y < (6 if w == 32 else 3):
                out[y][x] = '5'
            if base < 4 and d > 1 + ((w // 4 - 1) if not base else 0):
                out[y][x] = '2' if base == 0 else '1'
            if base == 0 and d < 3:
                out[y][x] = '5'
    if w == 32:
        stamp(_LEAF, 1, -1, 2)
        stamp(_LEAF, 28, 0, 2, True)
    if w == h == 32:
        stamp(_LOBE, -2, 3, 1)
        stamp(_LOBE, 25, 4, 1, True)
    if h == 32:
        stamp(_LEAF, -1, h - 5, 1, True)
        stamp(_LEAF, w - 4, h - 5, 1)
    # Circular dark underlayer. This shows between the lighter banks of leaves.
    for y in range(3, h - 1):
        for x in range(1, w - 1):
            if ((x - w // 2) * 2 / w) ** 2 + ((y - h // 2) * 2 / h) ** 2 < 0.93:
                out[y][x] = '3' if y < h * 0.75 else '1'

    mid = w // 2
    if h == 32:
        stamp(
            ('1cc1cc1 ', '1cd1cc1 ', '1dcccdc1', '1ddccdc1', '1cdccdc1', 'ccdc1ccc', 'cdcc11cc', 'cc11111c'),
            mid - 4,
            h - 9,
        )
        stamp(_LEAF, mid - 8, h - 6, 2)
        stamp(_LEAF, mid + 4, h - 6, 1, True)
    if w == 32 and h == 32:
        # Bottom skirts stay in cool shadow, the high branches catch the sun.
        stamps = [
            (_LOBE, 1, 22, 1),
            (_LOBE, 7, 21, 2),
            (_LOBE, 17, 21, 1),
            (_LOBE, 23, 21, 0),
            (_ROUND, 0, 15, 2),
            (_SPRAY, 8, 18, 2),
            (_ROUND, 15, 18, 1),
            (_LOBE, 23, 16, 1),
            (_SPRAY, 1, 9, 3),
            (_ROUND, 8, 12, 4),
            (_LOBE, 16, 13, 3),
            (_SPRAY, 20, 10, 2),
        ]
        if variant == 0:
            stamps += [
                (_ROUND, 15, 6, 3),
                (_ROUND, 3, 5, 4),
                (_SPRAY, 9, 6, 5),
                (_LOBE, 17, 3, 4),
                (_ROUND, 9, 0, 5),
                (_LEAF, 6, 3, 6),
                (_LEAF, 21, 8, 4),
            ]
        elif variant == 1:
            stamps += [
                (_SPRAY, 2, 6, 4),
                (_LOBE, 9, 8, 4),
                (_ROUND, 17, 6, 3),
                (_ROUND, 6, 2, 5),
                (_SPRAY, 13, 1, 5),
                (_LEAF, 10, 0, 6),
                (_LEAF, 19, 7, 5),
            ]
        else:
            # A lower, broad shade tree with the tops of small bushes behind it.
            stamps += [
                (_LOBE, 14, -1, 2),
                (_ROUND, 4, 0, 1),
                (_SPRAY, 19, 1, 2),
                (_ROUND, 4, 8, 4),
                (_SPRAY, 12, 10, 3),
                (_ROUND, 18, 7, 3),
                (_LOBE, 6, 4, 4),
                (_ROUND, 13, 3, 5),
                (_LEAF, 11, 6, 6),
            ]
    elif w == 32:
        stamps = [
            (_LOBE, 0, 8, 0),
            (_LOBE, 7, 9, 1),
            (_LOBE, 16, 9, 1),
            (_LOBE, 23, 8, 0),
            (_ROUND, 0, 4, 2),
            (_ROUND, 7, 5, 3),
            (_ROUND, 18, 5, 2),
            (_LEAF, 27, 4, 2),
            (_LOBE, 2, 1, 4),
            (_SPRAY, 8, 0, 5),
            (_ROUND, 16, 1, 4),
            (_LEAF, 24, 3, 4),
        ]
    elif h == 32:
        stamps = [
            (_LOBE, 0, 22, 1),
            (_LOBE, 7, 22, 0),
            (_ROUND, 2, 19, 2),
            (_LOBE, 0, 14, 3),
            (_SPRAY, 4, 13, 2),
            (_LOBE, 1, 9, 4),
            (_ROUND, 4, 7, 3),
            (_ROUND, 1, 3, 4),
            (_LOBE, 4, 0, 5),
        ]
    else:
        stamps = [
            (_LOBE, 0, 7, 1),
            (_LOBE, 7, 8, 0),
            (_SPRAY if variant == 1 else _ROUND, 3, 4, 2),
            (_LOBE, 0, 3, 3),
            (_LOBE, 6, 2, 4),
            (_LOBE, 2, 0, 5),
        ]
    for k, (art, x, y, lift) in enumerate(stamps):
        stamp(art, x, y, lift, (k + variant) % 3 == 2)
    if variant == 2 and w == h == 16:
        stamp((' f ', 'fef', ' f '), 3, 6)
        stamp((' f ', 'fef', ' f '), 8, 3)
        stamp(('e ', ' f'), 11, 9)
    return tuple(''.join(line) for line in out)


def _split(cols, rows, variant):
    art = _canopy(16 * cols, 16 * rows, variant)
    return tuple(
        tuple(row[x : x + 16] for row in art[y : y + 16])
        for y in range(0, rows * 16, 16)
        for x in range(0, cols * 16, 16)
    )


_LARGE = tuple(_split(2, 2, k) for k in range(3))
_WIDE = _split(2, 1, 0)
_SLIM = _split(1, 2, 0)
_SMALL = tuple(_split(1, 1, k)[0] for k in range(3))


def _seed(x, y):
    return ((x * 413 + y * 227 + x * y * 83) ^ ((x + 3 * y) * 153)) % 337


def compact(x, y, has):
    """One large tree and individual shrubs for graphics-heavy towns."""
    return hedge(x, y, has, limited=True)


def hedge(x, y, has, limited=False):
    """Select a solid footprint. Pass a predicate that is false off the map."""

    # Stagger alternate rows of large trees. Allow off-grid anchors beside
    # open ground, but draw a tree only if all four cells choose its anchor.
    def choose(i, j):
        return min(
            (
                (b % 2, (a + b // 2) % 2, a, b)
                for b in (j - 1, j)
                for a in (i - 1, i)
                if has(a, b) and has(a + 1, b) and has(a, b + 1) and has(a + 1, b + 1)
            ),
            default=None,
        )

    best = choose(x, y)
    if best:
        _, _, a, b = best
        if all(choose(a + p, b + q) == best for p in (0, 1) for q in (0, 1)):
            return _LARGE[0 if limited else _seed(a, b) % len(_LARGE)][(y - b) * 2 + x - a]

    if limited:
        return _SMALL[_seed(x, y) % 2]

    # Narrow runs take long shrubs or slender trees. Require the same
    # one-cell width on both halves so these can never compete with a tree.
    i = x - x % 2
    if has(i, y) and has(i + 1, y) and not any(has(j, k) for j in (i, i + 1) for k in (y - 1, y + 1)):
        return _WIDE[x - i]
    i = y - y % 2
    if has(x, i) and has(x, i + 1) and not any(has(j, k) for j in (x - 1, x + 1) for k in (i, i + 1)):
        return _SLIM[y - i]

    s = _seed(x, y)
    return _SMALL[2 if s % 13 == 5 else s % 2]
