"""Original Black Ledger Cianwood coast, sea routes and four island caves."""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "crossroads/johto/authoring/coast"
ROUTE40, ROUTE41, CITY = "JohtoRoute40", "JohtoRoute41", "CianwoodCity"
CAVES = tuple(f"WhirlIslands_{i}F" for i in range(1, 5))
HOME, SHOP, WORKSHOP, GYM = (
    "CianwoodCity_Residence", "CianwoodPharmacy", "CianwoodCity_Workshop",
    "CianwoodCity_Gym",
)
OWNED = (ROUTE40, ROUTE41, CITY, *CAVES, HOME, SHOP, WORKSHOP, GYM)
NEW = ()

SEA, DEEP, EDGE = 0x1170, 0x1171, 0x1570
SAND, GRASS, ROAD = 0x3124, 0x3001, 0x3202
ROCK, TREE = 0x0471, 0x04C6
# The cave bank's opaque black tile masks the map boundary on actual GBA.
CAVE_FLOOR, CAVE_VOID = 0x3201, 0x0645
INDOOR_VOID = 0x0601
MOUTHS = ((12, 10), (33, 10), (12, 31), (33, 31))
PHARMACY_METAS = tuple(range(0x3E0, 0x3F0))
PHARMACY_SCRIPT = """CianwoodPharmacy_MapScripts::
    .byte 0

Coast_CianwoodPharmacy_Clerk::
    lock
    faceplayer
    message Coast_CianwoodPharmacy_Greeting
    waitmessage
    pokemart Coast_CianwoodPharmacy_Stock
    msgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
    release
    end

Coast_CianwoodPharmacy_Greeting:
    .string "We stock travel supplies and\\n"
    .string "herbal remedies for the crossing.$"

    .align 2
Coast_CianwoodPharmacy_Stock:
    .2byte ITEM_POKE_BALL, ITEM_POTION, ITEM_ANTIDOTE, ITEM_PARALYZE_HEAL
    .2byte ITEM_ENERGY_POWDER, ITEM_ENERGY_ROOT, ITEM_HEAL_POWDER, ITEM_REVIVAL_HERB
    pokemartlistend
"""


def pharmacy_picture():
    """Draw the original timber-front dispensary used by Black Ledger."""
    from PIL import Image, ImageDraw

    art = Image.new("P", (64, 64))
    d = ImageDraw.Draw(art)
    d.rectangle((6, 23, 57, 56), fill=1)
    d.rectangle((8, 23, 55, 55), fill=4)
    for y in (31, 37, 43, 49):
        d.line((8, y, 55, y), fill=3)
    d.rectangle((8, 55, 55, 58), fill=2)
    d.rectangle((9, 47, 15, 54), fill=3)
    # Glass shutters and a dispensary cross, with the single open entry at
    # the original warp threshold in the second frontage cell.
    d.rectangle((36, 36, 51, 49), fill=1)
    d.rectangle((38, 38, 49, 47), fill=10)
    d.rectangle((39, 39, 42, 43), fill=11)
    d.line((44, 38, 44, 47), fill=2)
    d.line((38, 43, 49, 43), fill=2)
    d.rectangle((15, 35, 32, 60), fill=2)
    d.rectangle((17, 37, 30, 58), fill=1)
    d.rectangle((18, 38, 29, 58), fill=12)
    d.rectangle((18, 57, 29, 60), fill=3)
    d.line((16, 61, 31, 61), fill=1)
    # Muted metal roof with tapered ribs and a narrow rain gutter.
    d.polygon(((11, 3), (52, 3), (62, 20), (62, 26),
               (1, 26), (1, 20)), fill=1)
    d.polygon(((12, 4), (51, 4), (60, 20), (60, 23),
               (3, 23), (3, 20)), fill=6)
    d.polygon(((13, 5), (50, 5), (56, 17), (7, 17)), fill=7)
    for x in (15, 24, 33, 42, 50):
        d.line((x, 6, 4 + (x-12)*55//40, 22), fill=5)
    d.line((5, 21, 58, 21), fill=8)
    d.line((3, 24, 60, 24), fill=5)
    d.rectangle((37, 25, 51, 33), fill=2)
    d.rectangle((38, 26, 50, 32), fill=13)
    d.rectangle((43, 27, 45, 31), fill=5)
    d.rectangle((42, 28, 46, 30), fill=5)
    return art


def pack_pharmacy(metas, attrs, sheets, protected, used_banks, used_metas):
    """Add the original dispensary to Cianwood's private graphics pool."""
    original = pharmacy_picture()
    assert not set(PHARMACY_METAS) & used_metas
    bank = next(i for i in range(12, 5, -1) if i not in used_banks)
    free = iter(i for i in range(512, 1024) if i not in protected)
    slots = {}
    # Cianwood roofs are dark blue. The dispensary keeps its own bank, so the
    # muted metal roof stays slate blue instead of borrowing grass greens.
    palette = (
        (0,0,0), (28,36,52), (72,64,58), (153,149,119),
        (213,204,167), (40,58,86), (58,86,124), (86,118,156),
        (128,156,184), (173,195,155), (80,118,129), (128,162,159),
        (48,52,64), (222,216,175), (123,102,80), (187,163,128),
    )
    ground = metas[0][8:12]
    for i, meta in enumerate(PHARMACY_METAS):
        x, y = i%4, i//4
        refs = []
        for dx, dy in ((0,0),(8,0),(0,8),(8,8)):
            left, top = x*16+dx, y*16+dy
            glyph=original.crop((left,top,left+8,top+8))
            key=glyph.tobytes()
            if key not in slots:
                index=next(free)
                slots[key]=index
                target=index-512
                sheets[1].paste(glyph,(target%16*8,target//16*8))
            refs.append(slots[key]|(bank<<12))
        start=(meta-512)*8
        metas[1][start:start+8]=ground+refs
        at=0x1000 if y>=2 else 0
        attrs[1][meta-512]=at|(0x69 if i==13 else 0)
    data = ("JASC-PAL\r\n0100\r\n16\r\n" +
            "".join(f"{r} {g} {b}\r\n" for r,g,b in palette)).encode()
    return bank, data


class Plane:
    def __init__(self, size, fill):
        self.width, self.height = size
        self.cells = [fill] * (self.width * self.height)

    def cell(self, x, y, word):
        assert 0 <= x < self.width and 0 <= y < self.height, (x, y)
        self.cells[y * self.width + x] = word

    def get(self, x, y):
        return self.cells[y * self.width + x]

    def box(self, x, y, width, height, word):
        for row in range(y, y + height):
            for col in range(x, x + width):
                self.cell(col, row, word)

    def stamp(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, word in enumerate(row):
                self.cell(x + dx, y + dy, word)

    def old_box(self, x, y, width, height, baseline):
        for row in range(y, y + height):
            start = row * self.width + x
            self.cells[start:start + width] = baseline[start:start + width]

    def word_bytes(self):
        return struct.pack(f"<{len(self.cells)}H", *self.cells)


def recorded_plane(name, size):
    return struct.unpack(f"<{size[0] * size[1]}H", (ART / name).read_bytes())


def seashore(scene, shelves):
    """Paint crooked dry shorelines, then place water transitions outside them."""
    land = {(x, y) for x0, y0, width, height in shelves
            for y in range(y0, y0 + height) for x in range(x0, x0 + width)}
    for x, y in land:
        scene.cell(x, y, SAND)
    # Thin water-side coast tiles keep native Surf behavior. Match the existing
    # palette and tile IDs at the old route seams.
    for x, y in sorted(land):
        for dx, dy, graphic in ((-1, 0, 0x123), (1, 0, 0x125), (0, 1, 0x12C)):
            a, b = x + dx, y + dy
            if 0 <= a < scene.width and 0 <= b < scene.height and scene.get(a, b) == SEA:
                scene.cell(a, b, 0x1000 | graphic)


def rock_spurs(scene, patches):
    for x, y, lengths in patches:
        # The top of the spur is solid. The last row is the visible rock face.
        for dy, width in enumerate(lengths):
            graphic = 0x0479 if dy == len(lengths) - 1 else ROCK
            for dx in range(width):
                scene.cell(x + dx, y + dy, graphic)
        if lengths[-1] >= 2:
            scene.cell(x, y + len(lengths) - 1, 0x0475)
            scene.cell(x + lengths[-1] - 1, y + len(lengths) - 1, 0x0476)


def make_route40(size):
    assert size == (32, 48)
    s = Plane(size, SEA)
    # Windward headland, public shelter and an offset cove of tidal shelves.
    seashore(s, ((5, 3, 10, 8), (5, 11, 16, 6), (8, 17, 12, 6),
                 (11, 23, 14, 7), (15, 30, 8, 2), (5, 38, 6, 4)))
    s.box(8, 3, 8, 9, GRASS)
    s.box(9, 12, 7, 5, GRASS)
    s.box(12, 17, 6, 6, GRASS)
    s.box(12, 26, 13, 2, 0x31FF)
    s.box(8, 17, 3, 4, GRASS)
    s.stamp(10, 19, ((0x04C6, 0x04C7), (0x04C6, 0x04C7)))
    rock_spurs(s, ((0, 0, (18, 18, 16, 13, 9)), (4, 6, (3, 4, 3)),
                   (10, 36, (4, 5, 4)), (24, 39, (3, 4, 4, 2))))
    s.box(24, 24, 1, 5, SAND)
    established = recorded_plane("route40-olivine-seam.bin", size)
    s.old_box(25, 0, 7, size[1], established)
    s.box(25, 25, 4, 3, SAND)
    return s


def make_route41(size):
    assert size == (48, 48)
    s = Plane(size, SEA)
    # Distinct dry shelves create two navigable open-water crossings. All
    # four historic cave mouths remain at their established coordinates.
    seashore(s, ((8, 6, 8, 4), (6, 10, 13, 4), (8, 14, 9, 4),
                 (31, 4, 6, 3), (29, 7, 13, 7), (31, 14, 11, 3),
                 (7, 27, 10, 7), (4, 34, 13, 4), (7, 38, 6, 3),
                 (31, 27, 9, 5), (28, 32, 15, 6), (33, 38, 12, 4),
                 (18, 24, 8, 6)))
    for x, y in MOUTHS:
        s.stamp(x - 1, y - 2, ((0x0471, 0x0471, 0x0475),
                               (0x047C, 0x0464, 0x047D),
                               (0x0474, 0x00A7, 0x0491)))
        s.box(x - 1, y + 1, 3, 2, SAND)
    for x, y, width, height in ((8, 13, 6, 3), (37, 13, 4, 3),
                                 (7, 35, 6, 3), (34, 35, 6, 3), (19, 24, 6, 2)):
        s.box(x, y, width, height, GRASS)
    for x, y in ((9, 15), (7, 36), (34, 37)):
        s.stamp(x, y, ((0x04C6, 0x04C7), (0x04C6, 0x04C7)))
    for x, y in ((8, 13), (13, 15), (39, 14), (12, 37), (37, 37), (39, 35)):
        s.cell(x, y, 0x3004)
    s.box(21, 26, 4, 3, ROAD)
    rock_spurs(s, ((6, 7, (3, 3, 2)), (15, 10, (4, 3)), (38, 9, (5, 4, 3, 2)),
                   (4, 29, (5, 4, 3)), (6, 36, (4, 3)), (38, 28, (4, 5, 4)),
                   (38, 39, (5, 4, 3)), (20, 39, (2, 3, 4, 3)),
                   (1, 7, (2, 3)), (1, 41, (2, 2)), (41, 19, (2, 4, 2))))
    # Offset reefs are charting cues. The darker water is still ordinary Surf.
    for x, y, width in ((23, 9, 4), (24, 10, 6), (24, 11, 3),
                        (18, 18, 3), (19, 19, 5), (20, 20, 4),
                        (23, 32, 4), (24, 33, 4), (23, 34, 3)):
        for col in range(x, x + width):
            if s.get(col, y) == SEA:
                s.cell(col, y, DEEP)
    return s


def make_city(size):
    assert size == (48, 44)
    s = Plane(size, SEA)
    seashore(s, ((3, 2, 28, 5), (2, 7, 34, 6), (2, 13, 38, 13),
                 (2, 26, 39, 10), (4, 36, 32, 6), (9, 42, 21, 2)))
    # Inland Cianwood is a planted valley. Public approaches run from the old
    # cliff track past the Gym and market to the low east quay.
    for x, y, width, height in ((5, 4, 24, 7), (4, 11, 27, 7), (5, 18, 30, 9),
                                 (5, 27, 28, 10), (8, 37, 18, 5)):
        s.box(x, y, width, height, GRASS)
    for x, y, width, height in ((11, 9, 8, 1), (18, 9, 2, 27),
                                 (12, 19, 18, 2), (19, 23, 19, 2),
                                 (25, 24, 4, 10), (9, 32, 19, 1),
                                 (9, 34, 8, 5), (18, 35, 15, 2),
                                 (20, 36, 3, 3)):
        s.box(x, y, width, height, ROAD)
    s.box(30, 23, 8, 3, ROAD)
    s.box(35, 22, 7, 6, SAND)
    s.box(37, 23, 6, 3, ROAD)
    s.box(43, 24, 3, 1, ROAD)
    # East-facing stone bluffs keep the historic mid-coast landing clear.
    rock_spurs(s, ((0, 0, (29, 30, 28, 23, 7)), (0, 5, (6, 5, 5, 4, 4)),
                   (1, 11, (4, 4, 3)), (0, 19, (4, 5, 4)), (1, 28, (4, 3, 2)),
                   (0, 37, (6, 7, 9, 10, 11, 12, 11)),
                   (29, 5, (4, 5, 3)), (32, 13, (4, 5, 4)),
                   (36, 16, (3, 4, 4, 2)), (39, 31, (3, 3, 3, 2)),
                   (28, 40, (6, 7, 5, 3))))
    for x, y in ((7, 11), (15, 12), (22, 9), (26, 11), (33, 11), (30, 21),
                 (7, 21), (11, 23), (8, 25), (22, 27), (15, 29), (33, 32),
                 (17, 39)):
        s.stamp(x, y, ((0x04C6, 0x04C7), (0x04C6, 0x04C7)))
    for x, y in ((10, 12), (20, 11), (21, 18), (23, 20), (10, 25),
                 (12, 26), (13, 27), (15, 27), (23, 30), (21, 39)):
        s.cell(x, y, 0x3004)
    original = recorded_plane("cianwood-established.bin", size)
    # Exact accepted Gym facade and existing services, workshop and homes.
    for x, y, width, height in ((8, 5, 4, 4), (8, 12, 8, 7), (28, 13, 4, 4),
                                 (8, 28, 4, 4), (24, 34, 4, 4),
                                 (11, 34, 3, 3)):
        s.old_box(x, y, width, height, original)
    for i, metatile in enumerate(PHARMACY_METAS):
        # Leaves only the visibly recessed door open. The original warp
        # coordinate and destination stay intact.
        s.cell(17+i%4, 30+i//4, metatile | (0x3000 if i==13 else 0x400))
    # Connect the high sea bluff to the market path by a dry shoulder.
    s.box(34, 15, 3, 1, SAND)
    s.box(36, 14, 2, 3, SAND)
    return s


def make_cave(size, index):
    assert size == (28, 22)
    s = Plane(size, CAVE_VOID)
    # Each cavern uses a different room outline and tidal-pool arrangement.
    # The shared numbered cave IDs and the individual prefabricated ladders
    # are retained for previous saves and reciprocal entry.
    plans = (
        ((3, 3, 24, 6), (2, 9, 25, 8), (7, 17, 9, 4), (19, 17, 5, 2)),
        ((2, 3, 25, 5), (3, 8, 24, 9), (4, 17, 20, 3)),
        ((2, 3, 24, 5), (2, 8, 11, 9), (8, 8, 16, 8), (15, 16, 12, 5)),
        ((3, 3, 23, 5), (2, 8, 25, 9), (6, 17, 20, 3), (17, 20, 7, 1)),
    )
    pools = (
        ((8, 5, 5, 4), (8, 9, 3, 2), (17, 11, 6, 3), (19, 14, 4, 1)),
        ((6, 7, 6, 6), (7, 13, 4, 2), (16, 6, 4, 4), (19, 9, 3, 3)),
        ((6, 6, 4, 8), (10, 10, 5, 4), (18, 9, 4, 5), (20, 14, 4, 3)),
        ((10, 7, 9, 6), (12, 13, 7, 2), (14, 6, 4, 1)),
    )
    props = (
        ((4, 8), (6, 12), (14, 8), (23, 8), (13, 15), (24, 15), (8, 17)),
        ((4, 6), (5, 14), (14, 9), (14, 12), (23, 13), (20, 16)),
        ((5, 6), (5, 12), (17, 7), (25, 7), (17, 15), (22, 18)),
        ((7, 6), (6, 10), (8, 12), (20, 11), (22, 15), (21, 16)),
    )
    for box in plans[index]:
        s.box(*box, CAVE_FLOOR)
    for box in pools[index]:
        s.box(*box, SEA)
    for x, y in props[index]:
        s.cell(x, y, 0x0602)
    # Interior walls wrap the hand-authored outlines. Painter stays one cell
    # outside of accessible space, so a visible aperture is never a blocker.
    for y in range(1, size[1] - 1):
        for x in range(1, size[0] - 1):
            if s.get(x, y) != CAVE_VOID:
                continue
            if s.get(x, y + 1) in (CAVE_FLOOR, SEA):
                s.cell(x, y, 0x062D)
            elif s.get(x, y - 1) in (CAVE_FLOOR, SEA):
                s.cell(x, y, 0x0611)
            elif s.get(x + 1, y) in (CAVE_FLOOR, SEA):
                s.cell(x, y, 0x0641)
            elif s.get(x - 1, y) in (CAVE_FLOOR, SEA):
                s.cell(x, y, 0x0640)
    return s


def indoor_scene(name, size, warps):
    s = Plane(size, INDOOR_VOID)
    w, h = size
    s.box(1, 1, w - 2, 2, 0x0605)
    s.box(1, 3, w - 2, h - 4, 0x3220)
    if name == HOME:
        s.stamp(1, 3, ((0x0676, 0x0677, 0x0676, 0x0677),))
        s.stamp(9, 2, ((0x065A, 0x065B), (0x065C, 0x065D)))
        s.stamp(1, 6, ((0x0671, 0x0672),))
        s.box(5, 5, 3, 3, 0x3221)
        s.cell(6, 6, 0x0662)
        s.stamp(11, 7, ((0x062A, 0x3220), (0x062A, 0x3220)))
    elif name == SHOP:
        s.stamp(7, 3, ((0x0276, 0x0277, 0x0276, 0x0277, 0x0276),
                        (0x0278, 0x0279, 0x0278, 0x0279, 0x0278)))
        # Counter behavior preserves a usable A interaction from the public
        # aisle, even when the clerk is a full tile behind the bench.
        s.stamp(8, 8, ((0x060A, 0x060C, 0x060C),))
        s.box(4, 7, 3, 1, 0x0634)
        s.box(10, 10, 2, 1, 0x0622)
    elif name == WORKSHOP:
        s.stamp(2, 2, ((0x0674, 0x0675, 0x0674, 0x0675),))
        s.stamp(4, 5, ((0x066A, 0x066B, 0x066A), (0x066E, 0x066F, 0x066E)))
        s.stamp(8, 7, ((0x066A, 0x066B, 0x066A, 0x066B),
                        (0x066E, 0x066F, 0x066E, 0x066F)))
        s.box(10, 3, 2, 2, 0x0634)
        s.cell(2, 8, 0x0654)
        s.cell(2, 9, 0x0654)
    else:
        # An open sparring lane flanked by training pads and storage. It is
        # free to explore using the existing Gym greeter and both exits.
        s.box(4, 4, 5, 5, 0x3221)
        s.box(10, 4, 5, 5, 0x3221)
        s.box(5, 12, 8, 4, 0x3221)
        s.box(2, 6, 1, 5, 0x064C)
        s.box(15, 6, 1, 5, 0x064C)
        s.box(3, 14, 1, 2, 0x0672)
        s.box(14, 14, 1, 2, 0x0672)
        for x in (5, 8, 10, 13):
            s.cell(x, 4, 0x0622)
    for i, warp in enumerate(warps):
        s.cell(warp["x"], warp["y"], 0x0208 + i)
    return s


def wayfinding(maps, say):
    signs = {
        ROUTE40: ("ROUTE 40. East to OLIVINE. South through the open channel to the island shelves.",),
        ROUTE41: ("ROUTE 41. North to OLIVINE. West along the channel to CIANWOOD.",
                  "NORTHWEST SHELF. A dry ladder descends into the outer galleries.",
                  "NORTHEAST SHELF. The cave leads to the tidal cistern.",
                  "SOUTHWEST SHELF. Follow the pale stone through the lower cuts.",
                  "SOUTHEAST SHELF. The passage reaches the blowhole chamber."),
        CAVES[0]: ("OUTER GALLERIES. The southern ladder returns to the northwest shore.",),
        CAVES[1]: ("TIDAL CISTERN. A dry passage runs along the far side of the pool.",),
        CAVES[2]: ("LOWER CUTS. The east passage bends around the split pool.",),
        CAVES[3]: ("BLOWHOLE CHAMBER. The lower ladder returns to the southeast shelf.",),
        HOME: ("Coats and spare linens are stacked beside the window.",),
        SHOP: ("Fresh dressings and spare bandages are kept above the dispensary shelves.",),
        WORKSHOP: ("DRY BENCH. Keep wet ropes outside. Spare pins are in the lower cabinet.",),
        GYM: ("TRAINING FLOOR. Clear the marked pads before the next session.",),
    }
    for name, messages in signs.items():
        events = maps[name]["bg_events"]
        assert len(events) == len(messages)
        for i, (event, message) in enumerate(zip(events, messages)):
            script = f"Coast_{name}_Notice{i}"
            event["script"] = script
            say(script, message, "SIGN")
    guides = (
        "Water collects in these galleries at high tide. The dry path turns above the pool.",
        "The builders left a shelf around the cistern. Take it if you prefer dry footing.",
        "The pale cuts in the rock catch the light. The darker patches mark the pool edges.",
        "From the southern ledge you can hear the tide pulsing through the rock.",
    )
    interior_guides = (
        "I open the window on clear days. The salt wears out its hinges in storm weather.",
        "Keep medicines dry on the upper shelves. The clerk can help with supplies.",
        "The long bench is for wet ropes. Small fittings dry beside the spare pin drawers.",
    )
    for name, line in zip((*CAVES, HOME, SHOP, WORKSHOP), (*guides, *interior_guides)):
        script = f"Coast_{name}_Guide"
        maps[name]["object_events"][0]["script"] = script
        say(script, line)


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(name in maps for name in OWNED):
        return {}
    authored = {ROUTE40: make_route40(sizes[ROUTE40]),
                ROUTE41: make_route41(sizes[ROUTE41]),
                CITY: make_city(sizes[CITY])}
    authored.update((name, make_cave(sizes[name], index)) for index, name in enumerate(CAVES))
    for name in (HOME, SHOP, WORKSHOP, GYM):
        warps = maps[name]["warp_events"]
        if name in (SHOP, WORKSHOP):
            maps[name]["bg_events"][0].update(x=12)
        # The normal owner Gym pass supplies the established second return
        # mat after this installation pass. Its original index remains zero.
        if name == GYM and len(warps) == 1:
            warps = [*warps, dict(warps[0], x=warps[0]["x"] + 1, dest_warp_id="7")]
            maps[name]["warp_events"] = warps
        authored[name] = indoor_scene(name, sizes[name], warps)
    for name, scene in authored.items():
        header = maps[name]
        old = by_layout[header["layout"]]
        identifier = "LAYOUT_BLACK_LEDGER_COAST_" + old["id"].removeprefix("LAYOUT_")
        folder = "data/layouts/BlackLedgerCoast" + name
        layout = dict(old, id=identifier, name="BlackLedgerCoast" + name.replace("_", "") + "_Layout",
                      blockdata_filepath=folder + "/map.bin", border_filepath=folder + "/border.bin")
        if name == ROUTE40:
            from ledger_coast_edge import generate
            generate(write)
            layout["primary_tileset"] = "gTileset_HgssOlivineCoastBuffer"
            layout["secondary_tileset"] = "gTileset_LedgerCoastEdge"
            # Olivine owns the opposite approach and the original offset.
            connection = dict(map="MAP_OLIVINE_CITY", direction="right", offset=-10)
            if connection not in header["connections"]:
                header["connections"].append(connection)
        if name == CITY:
            layout.update(primary_tileset="gTileset_BlGymCianwoodPrimary",
                          secondary_tileset="gTileset_BlGymCianwoodSecondary")
            header["warp_events"][2].update(x=11,y=18)
            if len(header["warp_events"]) == 7:
                header["warp_events"].append(dict(header["warp_events"][2], x=12, dest_warp_id="1"))
        for event in header["warp_events"]:
            x, y = event["x"], event["y"]
            if name in CAVES:
                scene.cell(x, y, 0x323F)
        for event in header["object_events"]:
            x, y = event["x"], event["y"]
            if name in CAVES:
                scene.cell(x, y, CAVE_FLOOR)
            elif name in (ROUTE40, ROUTE41):
                scene.cell(x, y, SAND)
            elif name == CITY:
                scene.cell(x, y, ROAD)
        for event in header["bg_events"]:
            x, y = event["x"], event["y"]
            if name in (ROUTE40, ROUTE41, CITY):
                scene.cell(x, y, 0x0403)
            elif name in CAVES:
                scene.cell(x, y, 0x0609)
            else:
                scene.cell(x, y, 0x0660)
        if identifier in by_layout:
            installed = by_layout[identifier]
            if name == ROUTE40 and installed == dict(layout, secondary_tileset="gTileset_WesternCity"):
                installed["secondary_tileset"] = layout["secondary_tileset"]
            assert installed == layout, (name, "layout ID changed")
        else:
            layouts.append(layout)
            by_layout[identifier] = layout
        border = EDGE if name in (ROUTE40, ROUTE41, CITY) else CAVE_VOID if name in CAVES else INDOOR_VOID
        write(layout["border_filepath"], struct.pack("<4H", border, border, border, border))
        header["layout"] = identifier
        tiles[name] = scene.cells
    wayfinding(maps, say)
    maps[SHOP]["object_events"][1]["script"] = "Coast_CianwoodPharmacy_Clerk"
    return {SHOP: PHARMACY_SCRIPT}
