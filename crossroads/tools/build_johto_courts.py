"""Black Ledger's five Frontier courts and terraced training gardens.

All layouts are original. All graphics are from the existing project banks,
including the original WesternCity architecture. Drills only use VAR_RESULT.
"""
import json

from build_johto_coast import Plane, GRASS, ROAD, TREE
from build_johto_frontier import PROMENADE, SIGN, note
from johto_original_maps import ROOT, actor, new_header, portal, register_layout, stair_pair


GATE = "FrontierPierGate"
PARK = "FrontierCourtGardens"
FACTORY = "FrontierBattleFactory"
HALL = "FrontierBattleHall"
ARCADE = "FrontierBattleArcade"
CASTLE = "FrontierBattleCastle"
TOWER = "FrontierBattleTower"
UPPER = "FrontierTowerCourt"
NEW = ((GATE, PROMENADE), (PARK, GATE), (FACTORY, PARK), (HALL, PARK),
       (ARCADE, PARK), (CASTLE, PARK), (TOWER, PARK), (UPPER, TOWER))
OWNED = tuple(name for name, _ in NEW)

# Building anchor, optional widened bays, corresponding left return mat.
SITES = {
    GATE:    (20, 22, "house",   (0, 1, 2),          7),
    FACTORY: ( 5,  6, "theater", (0, 1, 1, 1, 2, 3), 9),
    HALL:    (30,  6, "theater", (0, 1, 1, 2, 3),   10),
    ARCADE:  ( 6, 18, "house",   (0, 1, 2),          8),
    CASTLE:  (31, 15, "bell",    (0, 1, 2),          9),
    TOWER:   (19,  3, "lighthouse", (0, 1, 2),       8),
}
FLOOR, TIMBER, CHARCOAL = 0x3218, 0x3220, 0x3323
POT, MONITOR, COUNTER, SEAT = 0x071F, 0x06C6, 0x070D, 0x061D
RACK = ((0x0781, 0x0782),)
FRONT = ((0x0208, 0x0209),)
TREE_PAIR = ((TREE, 0x04C7),)
ARCH = json.loads((ROOT / "crossroads/art/western/architecture.json").read_text())

# A short, replayable decision at each facility. No teams, prize items,
# progress variables or event flags are written.
DRILLS = {
    FACTORY: ("A loaner knows two Fire moves.\\nDo you know its type?",
              False, "Right. Check its summary before\\nchoosing a partner.",
              "Moves can be misleading.\\nCheck the summary for its type."),
    HALL: ("Your rival always moves first.\\nCan priority change that?",
           True, "Yes. Compare priority before\\ncomparing Speed.",
           "A higher priority move can go\\nfirst even at lower Speed."),
    ARCADE: ("The dial shows SUN.\\nDoes Water gain power?",
             False, "Right. Ordinary sun favors\\nFire attacks instead.",
             "Sun weakens Water moves.\\nTry the rain dial next time."),
    CASTLE: ("You need a cure for sleep.\\nWould a Potion work?",
             False, "Right. A Potion restores HP.\\nTry an Awakening for sleep.",
             "An Awakening wakes a sleeper.\\nSave the Potion for lost HP."),
    UPPER: ("A target changed to pure Flying.\\nCan a Rock move hit it hard?",
            True, "Right. Rock has the advantage\\nover Flying.",
            "Rock is strong against Flying.\\nCheck the chart once more."),
}


def drill(name):
    question, correct, yes, no = DRILLS[name]
    label = name + "_Drill"
    return f"""
{label}::
    lockall
    msgbox {label}_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, {"YES" if correct else "NO"}, {label}_Clear
    msgbox {label}_Retry, MSGBOX_DEFAULT
    releaseall
    end
{label}_Clear:
    playse SE_SUCCESS
    msgbox {label}_Answer, MSGBOX_DEFAULT
    releaseall
    end
{label}_Question:
    .string "{question}$"
{label}_Answer:
    .string "{yes}$"
{label}_Retry:
    .string "{no}$"
"""


def plaque(scene, m, x, y, label, text, say):
    note(scene, m, (x, y), "Courts_" + label, text, say, SIGN)


def cabinet(scene, m, x, y):
    # The two console halves are both live, with their graphics beneath
    # the player sprite. Neither half can hide Joe when he stands in front.
    for half in (0, 1):
        note(scene, m, (x+half, y), m["name"] + "_Drill", None, None, MONITOR+half)


def staff(m, x, y, graphic, suffix, text, say, facing="DOWN", script=None):
    label = "Courts_" + suffix
    m["object_events"].append(actor(x, y, graphic, script or label, facing))
    say(label, text)


def facade(scene, x0, y0, source, bays):
    """Keep every wall solid and only the one depicted door operable."""
    arch = ARCH[source]
    assert bays.count(arch["door_x"]) == 1
    for y in range(arch["height"]):
        for x, original in enumerate(bays):
            block = arch["start"] + y * arch["width"] + original
            door = (original, y) == (arch["door_x"], arch["door_y"])
            scene.cell(x0+x, y0+y, block | (0 if door else 0x400))
    return x0 + bays.index(arch["door_x"]), y0 + arch["door_y"]


def connect(source, door, room, left, y, scene, *, stairs=False):
    # One visible door in the street, a full-width carpet or stair inside.
    src = len(source["warp_events"])
    stair_pair(source, door, room, (left, y))
    room["warp_events"].append(portal(left+1, y, source["id"], src))
    scene.stamp(left, y, ((0x33FC, 0x33FC),) if stairs else FRONT)


def terrace(m, say):
    s = Plane((42, 30), TREE)
    s.box(2, 2, 38, 26, GRASS)
    for x in range(0, 42, 2):
        for y in (0, 1, 28, 29):
            s.stamp(x, y, TREE_PAIR)
    for x in (0, 40):
        for y in range(2, 28):
            s.stamp(x, y, TREE_PAIR)
    # Broad loop around a pair of planted parterres, with an upper
    # spectator walk and a central line directly to the Tower.
    for r in ((6,9,30,3), (6,21,30,2), (7,12,3,6), (32,11,3,4),
              (19,8,4,14), (20,25,3,2), (12,23,3,3), (27,23,3,3),
              (12,25,18,2)):
        s.box(*r, ROAD)
    for x in (13, 24):
        s.box(x, 13, 5, 6, 0x3121)
        for y in (13, 18):
            s.stamp(x, y, TREE_PAIR)
            s.stamp(x+3, y, TREE_PAIR)
        for y in (15, 16):
            s.stamp(x+1, y, ((0x3004, 0x3004, 0x3004),))
    for x in (3, 12, 16, 23, 27, 37):
        for y in (4, 5):
            s.stamp(x, y, TREE_PAIR)
        for y in (3, 6):
            s.box(x, y, 2, 1, 0x3004)
    for x in (3, 37):
        for y in (11, 12, 17, 18, 23, 24):
            s.stamp(x, y, TREE_PAIR)
    for x in (7, 31):
        s.box(x, 24, 4, 2, 0x3004)
        for xx in (x, x+2):
            s.stamp(xx, 26, TREE_PAIR)
    # Edge paving continues the stone marquee base at the lamp and spire.
    s.box(18, 2, 5, 1, ROAD)
    s.box(18, 3, 1, 5, ROAD)
    s.box(22, 3, 1, 5, ROAD)
    s.box(30, 14, 5, 1, ROAD)
    s.box(30, 15, 1, 6, ROAD)
    s.box(34, 15, 1, 6, ROAD)
    staff(m, 22, 16, "LASS", "Gardener",
          "I race my brother around the beds. He cuts through the flowers. I tell him that costs a lap.", say)
    staff(m, 28, 10, "BOY_1", "Spectator",
          "There are five practice screens. The last one is all the way up the tower.", say, "LEFT")
    plaque(s, m, 20, 25, "PierReturn", "PIER GATE. Take the steps down for Route 40 and Olivine.", say)
    for name, x, y, label in (
        (FACTORY,8,9,"FACTORY. Rental team workshop."),
        (HALL,32,9,"HALL. Solo training lanes."),
        (ARCADE,6,21,"ARCADE. Weather wheel."),
        (CASTLE,31,21,"CASTLE. Supply challenge."),
        (TOWER,19,8,"TOWER. Upper practice court."),
    ):
        plaque(s, m, x, y, name, label, say)
    return s


def room(width, height, floor):
    s = Plane((width, height), 0x0601)
    s.box(1, 2, width-2, height-3, floor)
    s.box(1, 0, width-2, 1, 0x0605)
    s.box(1, 1, width-2, 1, 0x060D)
    for x in (width//2-2, width//2+1):
        s.cell(x, 1, 0x060E)
    for x in (3, width-4):
        s.cell(x, 1, 0x060F)
        s.cell(x, 2, POT)
    return s


def rooms(maps, say):
    gate = room(16, 12, FLOOR)
    gate.box(7, 3, 2, 8, 0x339D)
    gate.box(2, 5, 4, 1, COUNTER)
    gate.stamp(11, 2, RACK)
    gate.box(10, 7, 3, 1, SEAT)
    gate.stamp(2,8, ((0x0692, 0x0693), (0x06B0, 0x06B1)))
    gate.cell(13, 7, POT)
    staff(maps[GATE], 4, 4, "SAILOR", "Steward",
          "Up the steps for the gardens. Each court has a practice drill. No points or entry fee.", say)
    note(gate, maps[GATE], (12, 2), "Courts_GateChart",
         "Factory and Arcade west. Hall and Castle east. Tower at the north end.", say, 0x0782)

    factory = room(20, 14, CHARCOAL)
    factory.box(7, 3, 6, 9, FLOOR)
    for x in (2, 14):
        for y in (4, 8):
            factory.stamp(x, y, ((0x0781, 0x0782, 0x0781, 0x0782),))
            factory.box(x, y+1, 4, 1, 0x0674)
    factory.box(8, 5, 4, 1, COUNTER)
    for x in (2,14):
        factory.box(x,11,4,1,SEAT)
    cabinet(factory, maps[FACTORY], 9, 8)
    staff(maps[FACTORY], 10, 4, "SCIENTIST_1", "Technician",
          "The racks hold sample team sheets. Test your eye for a loaner on the screen behind you.", say,
          script="BlackLedgerFrontier_Factory")
    staff(maps[FACTORY], 6, 7, "MAN_1", "Mechanic",
          "I sort by job first. A fast attacker and a steady defender cover different risks.", say, "LEFT")

    hall = room(22, 14, TIMBER)
    for x in (4, 9, 14):
        hall.box(x, 3, 4, 8, 0x333C)
        hall.box(x+1, 4, 2, 6, FLOOR)
        hall.box(x+1, 6, 2, 1, CHARCOAL)
    for x in (2, 19):
        for y in (4, 7, 10):
            hall.cell(x, y, SEAT)
    cabinet(hall, maps[HALL], 11, 3)
    staff(maps[HALL], 5, 5, "BLACK_BELT", "Sprinter",
          "One partner, one lane. When I lose a race, I review the order of moves at the central monitor.", say,
          script="BlackLedgerFrontier_Hall")
    staff(maps[HALL], 16, 9, "EXPERT_F", "Official",
          "Start at the far end. Stop on the dark strip in the middle. Try it from both ends.", say, "UP")

    arcade = room(18, 15, CHARCOAL)
    for x, y, w, h in ((6,3,6,9), (4,5,10,5)):
        arcade.box(x, y, w, h, TIMBER)
    for x, y in ((5,6), (11,6), (8,4), (8,9)):
        arcade.box(x, y, 2, 2, FLOOR)
    for x in (2, 15):
        for y in (5, 9):
            arcade.cell(x, y, 0x062A)
    cabinet(arcade, maps[ARCADE], 8, 7)
    for x in (2,13):
        arcade.box(x,12,3,1,SEAT)
        arcade.stamp(x,3,RACK)
    staff(maps[ARCADE], 13, 4, "GIRL_1", "Player",
          "The dial landed on sun all morning. I got caught in a shower on the way here.", say,
          script="BlackLedgerFrontier_Arcade")

    castle = room(20, 16, FLOOR)
    castle.box(8, 3, 4, 11, 0x339D)
    for x in (3, 13):
        castle.box(x, 6, 4, 1, COUNTER)
        castle.box(x, 10, 4, 1, 0x0674)
        castle.stamp(x, 3, RACK)
        castle.stamp(x+2, 3, RACK)
        castle.cell(x+1, 11, SEAT)
    cabinet(castle, maps[CASTLE], 10, 4)
    staff(maps[CASTLE], 5, 5, "GENTLEMAN", "Keeper",
          "Every supply costs space in your bag. Which remedy would you pack for a sleeping partner?", say,
          script="BlackLedgerFrontier_Castle")
    staff(maps[CASTLE], 14, 5, "WOMAN_1", "Curator",
          "The practice screen asks you to pick a remedy. You can try it with an empty bag.", say)

    tower = room(18, 13, TIMBER)
    tower.box(7, 3, 4, 9, FLOOR)
    tower.box(2, 5, 4, 1, COUNTER)
    tower.box(12, 6, 3, 1, SEAT)
    tower.box(12, 9, 3, 1, SEAT)
    tower.stamp(2, 9, RACK)
    tower.cell(11, 3, POT)
    staff(maps[TOWER], 4, 4, "WOMAN_3", "LiftGuide",
          "The court is upstairs on the right. Take your time with the last drill.", say,
          script="BlackLedgerFrontier_Tower")
    note(tower, maps[TOWER], (3,9), "Courts_Archive",
         "Training log. Feet apart, knees bent. Watch the other side of the floor.", say, 0x0782)

    top = room(20, 15, CHARCOAL)
    top.box(5, 3, 10, 9, TIMBER)
    top.box(6, 4, 8, 7, FLOOR)
    top.box(5, 7, 10, 1, TIMBER)
    top.box(9, 6, 2, 3, CHARCOAL)
    top.stamp(15,12,RACK)
    top.cell(17,12,POT)
    for x in (2, 17):
        for y in (5, 7, 9):
            top.cell(x, y, SEAT)
    cabinet(top, maps[UPPER], 10, 3)
    staff(maps[UPPER], 14, 7, "EXPERT_M", "Umpire",
          "The sea breeze is strong up here. Even a small change in the wind can change a flight path.", say, "LEFT")
    stair_pair(maps[TOWER], (14,3), maps[UPPER], (3,11))
    tower.cell(14, 3, 0x33FC)
    top.cell(3, 11, 0x33FD)
    return {GATE:gate, FACTORY:factory, HALL:hall, ARCADE:arcade, CASTLE:castle,
            TOWER:tower, UPPER:top}


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(n in maps for n in OWNED):
        return {}
    prom = maps[PROMENADE]
    pier = Plane(sizes[PROMENADE], 0)
    pier.cells = tiles[PROMENADE]
    assert len(prom["warp_events"]) == 1 and sizes[PROMENADE] == (32,24)
    park = maps[PARK] = new_header(PARK, prom["region_map_section"], "MUS_B_FRONTIER", outdoor=True)
    scenes = rooms(maps, say)
    scenes[PARK] = terrace(park, say)
    # The established three-lane timber crossing and gallery stay in place.
    door = facade(pier, 9, 7, "house", (0,1,2))
    plaque(pier, prom, 9, 10, "Front", "PIER GATE. Steps up to the five Frontier courts.", say)
    connect(prom, door, maps[GATE], 7, 11, scenes[GATE])
    for name, (x, y, source, bays, left) in SITES.items():
        door = facade(scenes[PARK], x, y, source, bays)
        inside = scenes[name]
        is_gate = name == GATE
        connect(park, door, maps[name], left, 2 if is_gate else inside.height-1,
                inside, stairs=is_gate)
    scripts = {}
    for name in OWNED:
        s = scenes[name]
        banks = (("gTileset_General", "gTileset_WesternCity", TREE) if name == PARK else
                 ("gTileset_Building", "gTileset_WesternInteriors", 0x0601))
        register_layout(maps[name], layouts, by_layout, s.width, s.height, *banks[:2], write, banks[2])
        sizes[name] = s.width, s.height
        tiles[name] = s.cells
        scripts[name] = f"{name}_MapScripts::\n    .byte 0\n"
        if name in DRILLS:
            scripts[name] += drill(name)
    return scripts
