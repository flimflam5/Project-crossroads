"""Render the HGSS Route 37 cell with the two existing GBA scrolling connections."""
import json
import struct
from pathlib import Path

from build_hgss_route31_assets import project_cell

ROOT = Path(__file__).resolve().parents[2]
NAME = "JohtoRoute37"
LAYOUT = "LAYOUT_HGSS_JOHTO_ROUTE37"
WEST = NORTH = 7
WIDTH = HEIGHT = 39
FOREST, MEADOW, ENCOUNTER_GRASS, PATH, LEDGE, SIGN = 0x8006, 0x400, 2, 0, 0x803b, 0x8000
APRICORNS = [(17,10,"Red"), (22,10,"Blue"), (20,12,"Black")]
OLD_DIG_SIGN = (10,31)
DIG_SIGN = (16,30)
SIGNS = [(4,6,"North"), (*DIG_SIGN,"Dig")]


def render():
    fact = json.loads((ROOT / "crossroads/hgss/canonical_events/johto-outdoor-geometry.json").read_text())["areas"]["MAP_ROUTE_37"]
    assert fact["dimensions"] == [32,32] and fact["origin"] == [384,192] and not fact["warps"]
    grid = fact["cells"][0]["permissions"]
    assert len(grid) == 1024

    def at(x,y):
        return grid[y*32+x] if 0 <= x < 32 and 0 <= y < 32 else FOREST

    legacy = struct.unpack("<1120H", (ROOT / "data/layouts/JohtoRoute37/map.bin").read_bytes())
    cells = [0x04c6] * (WIDTH*HEIGHT)
    # The approved Ecruteak bottom edge uses these seven rows under its own
    # tileset while the camera scrolls. Preserve their original cells exactly.
    for y in range(NORTH):
        cells[y*WIDTH:y*WIDTH+28] = legacy[y*28:y*28+28]
    for y in range(32):
        for x in range(32):
            kind = at(x,y)
            # Keep the full Route 36 road usable. Move the sign off the
            # seamless boundary onto the nearby shoulder.
            if (x,y) == OLD_DIG_SIGN:
                kind = PATH
            elif (x,y) == DIG_SIGN:
                kind = SIGN
            if y >= 25:
                # Route 36 draws these rows before switching to Route 37's
                # tileset. Keep all graphics and attributes in General.
                value = {FOREST:0x04c6, MEADOW:0x3001, ENCOUNTER_GRASS:0x300d,
                         PATH:0x3121, SIGN:0x403}[kind]
            elif kind == FOREST:
                tx,ty = x//2*2,y//2*2
                whole = all(at(tx+dx,ty+dy)==FOREST for dy in (0,1) for dx in (0,1))
                tile = ((26,27),(18,19))[y%2][x%2] if whole else 5
                value = 0x400 | project_cell(tile)
            elif kind == MEADOW:
                value = 0x3000 | project_cell(1)
            elif kind == ENCOUNTER_GRASS:
                value = 0x3000 | project_cell(13)
            elif kind == LEDGE:
                value = 0x400 | project_cell(0x23b)
            elif kind == SIGN:
                value = 0x400 | project_cell(3)
            elif kind == PATH:
                dx = -1 if at(x-1,y)==MEADOW else 1 if at(x+1,y)==MEADOW else 0
                dy = -1 if at(x,y-1)==MEADOW else 1 if at(x,y+1)==MEADOW else 0
                tile = ((211,212,213),(219,220,221),(625,228,229))[dy+1][dx+1]
                value = 0x3000 | project_cell(tile)
            else:
                raise ValueError((x,y,kind))
            cells[(y+NORTH)*WIDTH+x+WEST] = value
    return cells


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if NAME not in maps:
        return
    directory = "data/layouts/HgssJohtoRoute37"
    layout = dict(by_layout["LAYOUT_JOHTO_ROUTE37"], id=LAYOUT, name="HgssJohtoRoute37_Layout", width=WIDTH, height=HEIGHT,
                  primary_tileset="gTileset_HgssEcruteakBuffer", secondary_tileset="gTileset_HnsRoutes30And31",
                  blockdata_filepath=directory+"/map.bin", border_filepath=directory+"/border.bin")
    if LAYOUT not in by_layout:
        layouts.append(layout)
        by_layout[LAYOUT] = layout
    assert by_layout[LAYOUT] == layout
    header = maps[NAME]
    header["layout"] = LAYOUT
    resident = header["object_events"][0]
    # The original NPC lies on the HGSS west trail at this same coordinate.
    # Retaining the first local ID and position also preserves its active save object.
    assert (resident["x"],resident["y"]) == (17,23)
    visitors = [resident]
    for x,y,colour in APRICORNS:
        script = f"Route37_{colour}Apricorn"
        visitors.append(dict(resident, x=x+WEST,y=y+NORTH,script=script,
                             graphics_id=("OBJ_EVENT_GFX_ROUTE33_APRICORN_BLACK" if colour == "Black"
                                          else f"OBJ_EVENT_GFX_ROUTE37_APRICORN_{colour.upper()}")))
        say(script, f"A {colour} Apricorn tree grows here.")
    header["object_events"] = visitors
    header["bg_events"] = [
        dict(header["bg_events"][0], x=x+WEST,y=y+NORTH,script=f"Route37_Sign{label}")
        for x,y,label in SIGNS
    ]
    say("Route37_SignNorth", "ROUTE 37 - North to ECRUTEAK CITY.", "SIGN")
    say("Route37_SignDig", "TRAINER TIPS: Use DIG in a cave to return to its entrance.", "SIGN")
    for c in header["connections"]:
        other = next(m for m in maps.values() if m["id"] == c["map"])
        # The former Route 36 has only three crossing cells at 27..29.
        # The full HGSS layout joins source x36..47 to route x11..22.
        old_south = other["id"] == "MAP_JOHTO_ROUTE36" and other["layout"] == "LAYOUT_JOHTO_ROUTE36"
        c["offset"] = -14 if old_south else -25
        next(edge for edge in other["connections"] if edge["map"]==header["id"])["offset"] = -c["offset"]
    sizes[NAME] = (WIDTH,HEIGHT)
    tiles[NAME] = render()
    write(layout["blockdata_filepath"], struct.pack(f"<{WIDTH*HEIGHT}H", *tiles[NAME]))
    write(layout["border_filepath"], struct.pack("<4H", *(0x04c6,)*4))
