"""Cut edges and wall faces for the Black Ledger Alph underground rooms."""

# The black of the underground void, the existing hall's teal shades, then
# the ochre and slate of the chamber masonry. All indices are opaque, including
# 1, so these pixels can be drawn entirely below the player.
_STONE = tuple(
    '000000 505068 88a8a8 a0c8b8 608080 '
    '302838 483840 605050 787068 989058 '
    'b8a858 c8c078 e0d898 d09048 d8d8e0'.split()
)
_DARK = ('1' * 16,) * 16

# Keep the precise silhouette and colors of the hall's horizontal wall, but
# flatten its foreground onto the backing layer. The original lower edge
# covered Joe's hair when he stood on the next row down.
_HALL = tuple(c * 16 for c in '1112344444443555')

# Narrow dressed stone edging. A recessed seam separates consecutive blocks.
_LEFT = (
    '1111116888888886',
    '11111169bccccca6',
    '11111169baa99a86',
    *('11111169ba99aa86',) * 11,
    '11111169aba9aa86',
    '1111116889888886',
)
_RIGHT = tuple(row[::-1] for row in _LEFT)
_FOOT = (
    '6666666666666666',
    '8cccccccccccccb7',
    '8baaaaaaaaaaaab7',
    '8ba9999999999ab7',
    '8baaaaaaaaaaaab7',
    '8aaaaaaaaaaaaa87',
    '7888888888888877',
    '6666666666666666',
) + _DARK[:8]
_CORNER = (
    '1111116666666666',
    '11111168ccccccb7',
    '11111168baaaaba7',
    '11111168ba998ba7',
    '11111168baaaaba7',
    '11111168aaaaa987',
    '1111116777777777',
    '1111116666666666',
) + _DARK[:8]
# Recessed stair treads on the solid sill immediately below the active exit.
_SILL = (
    '6bbbbbbbbbbbbbb6',
    '6aaaaaaaaaaaaaa6',
    '6888888888888886',
    '6777777777777776',
    '6aaaaaaaaaaaaaa6',
    '6888888888888886',
    '6777777777777776',
    '6666666666666666',
    '1888888888888881',
    '1777777777777771',
    '1666666666666661',
) + _DARK[:5]


# Preserve the copper and silver bands where the old pale border crossed
# the wall. The annexes share the copper variation.
def _crown(block):
    stripe = 'e' if block in (0x0400, 0x0407, 0x040C) else 'f'
    if block == 0x0402:
        return _DARK[:3] + (
            '6666666666666666',
            '8cccccccccccccc8',
            '8abbb888888bbba8',
            '8aaab8cccc8baaa8',
            '899ab8baab8ba998',
            '889ab8baab8ba988',
            '899ab8cccc8ba998',
            '8aaab888888baaa8',
            '8888888888888888',
            '8baaaabbbbaaaab8',
            '8aaaaaaaaaaaaaa8',
            '8999999999999998',
            '6888888888888886',
        )
    return _DARK[:3] + (
        '6666666666666666',
        'cccccccccccccccc',
        '8888888888888888',
        ('8' + stripe * 7) * 2,
        ('8' + stripe * 7) * 2,
        ('8' + stripe * 7) * 2,
        '8888888888888888',
        'bbbb9ccccccc9bbb',
        'bbbb9ccccccc9bbb',
        'aaaa9bbbbbbb9aaa',
        '8888888888888888',
        '9ccccccc9ccccccc',
        '9bbbbbbb9bbbbbbb',
    )


_CHAMBERS = ('RuinsOfAlph_NorthwestChamber', 'RuinsOfAlph_SouthwestChamber', 'RuinsOfAlph_NortheastChamber', 'RuinsOfAlph_SoutheastChamber')
_SECOND = ('RuinsOfAlph_NorthwestSecondRoom', 'RuinsOfAlph_SouthwestSecondRoom', 'RuinsOfAlph_NortheastSecondRoom', 'RuinsOfAlph_SoutheastSecondRoom')
_HIDDEN = ('RuinsOfAlph_NorthwestHiddenRoom', 'RuinsOfAlph_SouthwestHiddenRoom', 'RuinsOfAlph_NortheastHiddenRoom', 'RuinsOfAlph_SoutheastHiddenRoom')
_HALLS = ('RuinsOfAlph_HallEntrance', 'RuinsOfAlph_UndergroundHall')
_OLD = ('AlphChambers_1F', 'AlphChambers_2F', 'AlphChambers_3F')


# Blank annex metatiles have zero tile references on both layers. The
# underlying engine filler can then show a yellow brick surface right across
# the void, both inside the room's cutout and in its repeated border.
_VOID = {
    **{name: 0x041B for name in _SECOND},
    'RuinsOfAlph_NorthwestHiddenRoom': 0x0425,
    'RuinsOfAlph_SouthwestHiddenRoom': 0x0424,
    'RuinsOfAlph_NortheastHiddenRoom': 0x0424,
    'RuinsOfAlph_SoutheastHiddenRoom': 0x0424,
}


def border(name, block):
    """Replace repeated corner details outside the cutaway with darkness."""
    if (
        (name in _CHAMBERS and block == 0x0412)
        or (name in _OLD and block == 0x0611)
        or _VOID.get(name) == block
    ):
        return _STONE, _DARK
    return None


def pick(name, block, x, y, at):
    """Full-word matches deliberately omit every walkable or dynamic tile."""
    if _VOID.get(name) == block:
        return _STONE, _DARK
    if name in _HALLS and block == 0x040C:
        return _STONE, _HALL
    if name in _CHAMBERS:
        if block in (0x0412, 0x0406):
            side = _LEFT if x == 0 else _RIGHT
            return _STONE, _DARK[:3] + side[3:]
        if block in (0x0400, 0x0401, 0x0402, 0x0407, 0x0408, 0x040C, 0x040D) and y == 0:
            return _STONE, _crown(block)
        if block == 0x0410:
            return _STONE, _CORNER if x == 0 else tuple(row[::-1] for row in _CORNER)
        if block == 0x0411 and at(x, y - 1) == 0x3021:
            return _STONE, _SILL
        sides = {0x040E: _LEFT, 0x040F: _RIGHT, 0x040B: _FOOT}
    elif name in _SECOND:
        if block in (0x0400, 0x0401) and y == 2:
            return _STONE, _crown(block)
        if block == 0x0408:
            above = at(x, y - 1)
            if above == 0x301A:
                return _STONE, _SILL
            if above in (0x040B, 0x040C):
                return _STONE, _CORNER if above == 0x040B else tuple(row[::-1] for row in _CORNER)
        sides = {0x040B: _LEFT, 0x040C: _RIGHT, 0x0408: _FOOT}
    elif name in _HIDDEN:
        sides = {0x0407: _LEFT, 0x0408: _RIGHT, 0x040A: _FOOT}
    else:
        return None
    if block in sides:
        return _STONE, sides[block]
    return None
