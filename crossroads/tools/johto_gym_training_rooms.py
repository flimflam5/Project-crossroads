"""Lit practice floors inside four existing Black Ledger Gyms."""

import struct


# Native Building / WesternInteriors art with existing normal floor behaviour.
# Each room keeps the established footprint, doors, actor and notice.
TRAINING_NOTICES = {
    'AzaleaTown_Gym': 'Practice footwork on the marked pads. Keep the guide aisle clear.',
    'GoldenrodCity_Gym': 'Warm up along the side lanes. Leave the central court clear between sessions.',
    'MahoganyTown_Gym': 'The pale squares are footing markers. Walk through the centre to the doors.',
    'BlackthornCity_Gym': 'Return the practice equipment to its rack. Both lanes lead back to town.',
}

# Only these two side courts have a second storey. Both original exterior
# leaves stay in order and every other cell retains its previous physics.
STAIRS = {
    'MahoganyTown_Gym': (9,3,'MAP_MAHOGANY_GYM_BALANCE_ROOM'),
    'BlackthornCity_Gym': (12,4,'MAP_BLACKTHORN_GYM_LOFT'),
}

# floor, court, line, and the original court motif within the old walkable room
ROOMS = {
    'AzaleaTown_Gym': (0x218, 0x220, 0x323, ((5, 6, 3, 4), (10, 6, 3, 4), (5, 12, 3, 4), (10, 12, 3, 4))),
    'GoldenrodCity_Gym': (0x220, 0x218, 0x323, ((6, 5, 6, 11),)),
    'MahoganyTown_Gym': (0x33C, 0x218, 0x33D, ((5, 6, 7, 3), (5, 12, 7, 3))),
    'BlackthornCity_Gym': (0x323, 0x220, 0x218, ((6, 5, 5, 11), (4, 9, 2, 3), (11, 9, 2, 3))),
}
OLD_FLOOR = (0x3223, 0x3224)
NORMAL_FORM = struct.Struct('<360H')


def furnish(name, data, width, height):
    assert (width, height) == (18, 20), name
    background, court, line, zones = ROOMS[name]
    cells = list(NORMAL_FORM.unpack(data))

    def put(x, y, tile):
        index = y * width + x
        cells[index] = cells[index] & 0xFC00 | tile

    for y in range(2, height - 1):
        for x in range(1, width - 1):
            if cells[y * width + x] in OLD_FLOOR:
                put(x, y, background)
    for left, top, zone_width, zone_height in zones:
        for y in range(top, top + zone_height):
            for x in range(left, left + zone_width):
                assert cells[y * width + x] == 0x3000 | background, (name, x, y)
                edge = x in (left, left + zone_width - 1) or y in (top, top + zone_height - 1)
                put(x, y, line if edge else court)
    # An open run down the north guide aisle and southern entry. The small
    # stock wall decoration and equipment tiles occupy the old solid anchors.
    for x, tile in ((3, 0x20E), (8, 0x20F), (13, 0x20E)):
        put(x, 1, tile)
    for y in (5, 9, 13):
        for x in (2, 15):
            put(x, y, 0x22A if y == 9 else 0x21D)
    for x in (2, 3, 4):
        put(x, 3, 0x21D)
    put(14, 3, 0x21D)
    put(15, 2, 0x280)
    for x in range(1, width - 1):
        if x not in (6, 7):
            put(x, height - 1, 0x20D)
    if name in STAIRS:
        x,y,_ = STAIRS[name]
        assert cells[y*width+x] & 0xfc00 == 0x3000
        put(x,y,0x3fc)
    return NORMAL_FORM.pack(*cells)


def verify_training_floor(name, old, current, header):
    """Keep historical floor physics, and reject the old striped placeholders."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    source = root / 'data/tilesets/secondary/western_interiors/metatile_attributes.bin'
    data = source.read_bytes()
    attributes = struct.unpack(f'<{len(data)//2}H', data)
    before = list(NORMAL_FORM.unpack(old))
    after = NORMAL_FORM.unpack(current)
    left_entry, right_entry, *upper = header['warp_events']
    if name in STAIRS:
        x,y,dest = STAIRS[name]
        assert upper == [dict(x=x,y=y,elevation=0,dest_map=dest,dest_warp_id='0')]
        assert after[y*18+x] == 0x33fc and attributes[0x1fc] & 255 == 0x61
    else:
        assert not upper
    assert (left_entry['x'], left_entry['y'], right_entry['x'], right_entry['y']) == (6, 19, 7, 19)
    before[19 * 18 + 7] = 0x209  # Established two-leaf entrance alias.
    assert [word & 0xFC00 for word in before] == [word & 0xFC00 for word in after], name
    for x, tile in ((6, 0x208), (7, 0x209)):
        assert after[19 * 18 + x] == tile and attributes[tile % 512] & 255 == 0x65, name
    assert not set(after).intersection(OLD_FLOOR), (name, 'Striped old floor')
    walking = [word for word in after if word >> 10 == 12]
    assert walking.count(0x33fc) == int(name in STAIRS)
    assert len(set(walking)-{0x33fc}) == 3, (name, 'Incomplete court')
    assert all(attributes[(word & 1023) % 512] & 255 == 0
               for word in walking if word != 0x33fc), (name, 'New walking behaviour')
