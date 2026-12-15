"""Furnish Black Ledger's three Cherrygrove community buildings."""

ROOM_DIALOGUE = {
    "CherrygroveCity_Gym": (
        "The tables are here for neighbors to meet. The shelves hold records of the town and its harbor.",
        "Community notices and a list of names from the old harbor register.",
    ),
    "CherrygroveCity_Residence": (
        "Travelers can take a break here. Speak to the attendant near the beds if your Pokémon need a rest.",
        "Guest book. Please leave room for the next traveler.",
    ),
    "CherrygroveCity_Workshop": (
        "I sort tools at the back bench and mend tackle at the low table. Mind the crates by the door.",
        "Cherrygrove workshop ledger. The latest entry is for a set of fishing hooks.",
    ),
}

# These rooms use the project's Building and WesternInteriors tilesets. Draw
# each footprint in full so visible furniture and its collision agree.
TABLE = ((0x36A, 0x36B), (0x372, 0x373))
BED = ((0x358, 0x359), (0x360, 0x361))
BOOKCASE = ((0x276, 0x277), (0x2AE, 0x2AF))
ROOM_FURNITURE = {
    "CherrygroveCity_Gym": (
        (2, 2, BOOKCASE),
        (7, 2, BOOKCASE),
        (11, 2, ((0x258,),)),
        (5, 6, TABLE),
        (9, 6, TABLE),
        (4, 6, ((0x244,),)),
        (7, 7, ((0x244,),)),
        (8, 6, ((0x244,),)),
        (11, 7, ((0x244,),)),
        (1, 9, ((0x222,),)),
        (12, 9, ((0x222,),)),
    ),
    "CherrygroveCity_Residence": (
        (5, 2, BED),
        (8, 2, BED),
        (11, 2, ((0x258,),)),
        (1, 2, ((0x280,),)),
        (4, 7, ((0x24A, 0x24B), (0x252, 0x253))),
        (3, 8, ((0x244,),)),
        (6, 7, ((0x244,),)),
        (12, 6, ((0x222,),)),
    ),
    "CherrygroveCity_Workshop": (
        (1, 2, ((0x281,),)),
        (5, 2, TABLE),
        (8, 2, TABLE),
        (11, 2, ((0x258,),)),
        (10, 4, ((0x2A4, 0x2A5),)),
        (3, 7, TABLE),
        (10, 8, ((0x234, 0x23C),)),
        (12, 9, ((0x234,),)),
    ),
}

ROOM_RUGS = {
    "CherrygroveCity_Gym": (
        4, 5,
        (
            (0x394, 0x395, 0x395, 0x395, 0x395, 0x395, 0x395, 0x396),
            (0x39C, 0x39D, 0x39D, 0x39D, 0x39D, 0x39D, 0x39D, 0x39E),
            (0x39C, 0x39D, 0x39D, 0x39D, 0x39D, 0x39D, 0x39D, 0x39E),
            (0x3A4, 0x3A5, 0x3A5, 0x3A5, 0x3A5, 0x3A5, 0x3A5, 0x3A6),
        ),
    ),
    "CherrygroveCity_Residence": (
        3, 6,
        (
            (0x235, 0x236, 0x236, 0x237),
            (0x23D, 0x23E, 0x23E, 0x23F),
            (0x245, 0x246, 0x246, 0x247),
        ),
    ),
}


def furnish(maps, sizes, tiles):
    for name, furniture in ROOM_FURNITURE.items():
        area = maps[name]
        width, height = sizes[name]
        assert (width, height) == (14, 12), (name, width, height)
        cells = tiles[name]

        for y in range(2, height - 1):
            cells[y * width + 1 : y * width + width - 1] = [0x3220] * (width - 2)

        rug = ROOM_RUGS.get(name)
        if rug is not None:
            x, y, pattern = rug
            for row, line in enumerate(pattern, y):
                cells[row * width + x : row * width + x + len(line)] = [
                    0x3000 | tile for tile in line
                ]

        clear = {
            (event["x"], event["y"]) for event in area["object_events"]
        } | {(6, 10)}
        for x, y, pattern in furniture:
            for row, line in enumerate(pattern, y):
                for col, tile in enumerate(line, x):
                    assert (col, row) not in clear, (name, col, row)
                    cells[row * width + col] = 0x0400 | tile
