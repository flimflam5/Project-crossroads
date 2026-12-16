"""Lay out HGSS Route 29 and connect its gate to the established Route 46."""

import json
from build_hgss_route31_assets import ROOT, pack, project_cell, shorts, GROUND_IDS, ground_cell
from build_route29_gate import SOURCE, MAP_ID, portal

ROUTE = "JohtoRoute29"
NORTH = "JohtoRoute46"
GATE_FRONT = [(50, 5), (51, 5)]
GATE_REAR = [(13, 34), (14, 34)]
WIDTH, HEIGHT = 96, 32
FRONT_ID, REAR_ID = "LAYOUT_HGSS_JOHTO_ROUTE29", "LAYOUT_HGSS_ROUTE46_GATE_APPROACH"
SOURCE_PATH = ROOT / "crossroads/hgss/canonical_events/johto-outdoor-geometry.json"


def source_permissions():
    ref = json.loads(SOURCE_PATH.read_text())["areas"]["MAP_ROUTE_29"]
    assert (
        ref["dimensions"] == [WIDTH, HEIGHT]
        and [(v["x"], v["y"]) for v in ref["warps"]] == GATE_FRONT
    )
    return {
        (c["x"] * 32 + x, c["y"] * 32 + y): c["permissions"][y * 32 + x]
        for c in ref["cells"]
        for y in range(32)
        for x in range(32)
    }


def front_tiles():
    grid = source_permissions()
    donor = shorts(SOURCE / "data/layouts/Route29_hns/map.bin")
    tiles = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            p = grid[x, y]
            if x >= WIDTH - 7:
                # The bordering towns render these columns before switching
                # maps. Their common General primary owns all border artwork.
                if p & 0x8000:
                    cell = 0x4C6
                elif p == 2:
                    cell = 0x300D
                else:
                    cell = 0x3001
            else:
                bits = 0x400 if p & 0x8000 else 0x3000
                if p == 0x8006:
                    x0, y0 = x // 2 * 2, y // 2 * 2
                    footprint = all(
                        grid.get((x0 + i, y0 + j)) == p
                        for i in range(2)
                        for j in range(2)
                    )
                    # Show the trunk at the foot of a row of conifers.
                    if footprint:
                        pair = (0x22, 0x23) if y % 2 else (0x12, 0x13)
                        tile = pair[x % 2]
                    else:
                        tile = 5
                elif p == 0x8000:
                    tile = 0x79
                elif p in (0x8038, 0x8039, 0x803B, 0x803E):
                    tile = {0x8038: 0x86, 0x8039: 0x85, 0x803B: 0x87, 0x803E: 0x8E}[p]
                elif p == 2:
                    tile = 0x0D
                elif p == 0:
                    edge = (
                        grid.get((x, y - 1)) == 1024,
                        grid.get((x, y + 1)) == 1024,
                        grid.get((x - 1, y)) == 1024,
                        grid.get((x + 1, y)) == 1024,
                    )
                    top, bottom, left, right = edge
                    tile = (
                        (0xD3 if left else 0xD5 if right else 0xD4)
                        if top
                        else (
                            (0xE3 if left else 0xE5 if right else 0xE4)
                            if bottom
                            else 0xDB if left else 0xDD if right else 0xDC
                        )
                    )
                else:
                    tile = (0, 1, 8, 9)[2 * (y % 2) + x % 2]
                # Cherrygrove shares this bank. Use the same contiguous four-tile
                # sand path and keep both of its ground layers behind Joe.
                if x < 7 and p in (0,1024):
                    tile = 0xdc if 14 <= y <= 17 else 1
                cell = bits | (ground_cell(tile) if tile in GROUND_IDS else project_cell(tile))
            if 48 <= x <= 53 and 2 <= y <= 6:
                donor_cell = donor[(y + 5) * 70 + x - 16]
                cell = (donor_cell & 0xFC00) | project_cell(donor_cell & 1023)
            if (x, y) in ((5, 13), (86, 13)):
                cell = 0x403  # shared General sign
            tiles.append(cell)
    return tiles


def install(maps, sizes, tiles, layouts, bylayout, write, say):
    m = maps.get(ROUTE)
    if not m:
        return
    north = maps[NORTH]

    def layout(n, lid, w, h, values):
        old = bylayout[maps[n]["layout"]]
        root = "data/layouts/" + (
            "HgssRoute29" if n == ROUTE else "HgssRoute46GateApproach"
        )
        l = dict(
            old,
            id=lid,
            name=root.rsplit("/", 1)[1] + "_Layout",
            width=w,
            height=h,
            secondary_tileset="gTileset_HnsRoutes30And31",
            blockdata_filepath=root + "/map.bin",
            border_filepath=root + "/border.bin",
        )
        if lid not in bylayout:
            layouts.append(l)
            bylayout[lid] = l
        assert bylayout[lid] == l
        maps[n]["layout"] = lid
        sizes[n] = (w, h)
        tiles[n] = values
        write(l["blockdata_filepath"], pack(values))
        write(l["border_filepath"], pack([0x04C6] * 4))

    values = front_tiles()
    layout(ROUTE, FRONT_ID, WIDTH, HEIGHT, values)
    m["warp_events"] = [portal(x, y, MAP_ID, 0) for x, y in GATE_FRONT]
    m["connections"] = [c for c in m["connections"] if c["map"] != north["id"]]
    for c in m["connections"]:
        neighbor = next(v for v in maps.values() if v["id"] == c["map"])
        # Retain working crossings while each adjoining town is rebuilt.
        # The existing 48×44 towns carry their roads seven tiles farther south.
        dedicated = "HGSS" in neighbor["layout"]
        c["offset"] = 0 if dedicated else -7
        back = next(e for e in neighbor["connections"] if e["map"] == m["id"])
        back["offset"] = -c["offset"]
    resident = m["object_events"][0]
    resident.update(x=32, y=20)
    # Ordinary HGSS travellers and both temporary Cut trees, in source order.
    # Existing Black Ledger dialogue keeps its original local ID 1.
    for x, y, gfx, label, line in [
        (50, 26, "YOUNGSTER", "Rail", "When I head west, I jump down the ledges."),
        (46, 8, "FAT_MAN", "Gate", "This gate leads to ROUTE 46."),
        (
            24,
            11,
            "MAN_1",
            "Grass",
            "The tall grass is thicker on this side of the trail.",
        ),
        (20, 8, "APRICORN_TREE", "Apricorn", "A Green Apricorn tree grows here."),
    ]:
        script = "HgssRoute29_" + label
        m["object_events"].append(
            dict(resident, x=x, y=y, graphics_id="OBJ_EVENT_GFX_" + gfx, script=script)
        )
        say(script, line)
    for x, y, flag in ((53, 17, "FLAG_TEMP_10"), (43, 21, "FLAG_TEMP_11")):
        m["object_events"].append(
            dict(
                resident,
                x=x,
                y=y,
                graphics_id="OBJ_EVENT_GFX_CUTTABLE_TREE",
                script="EventScript_CutTree",
                flag=flag,
            )
        )
    m["bg_events"][0].update(x=5, y=13)
    m["bg_events"].append(
        dict(m["bg_events"][0], x=86, y=13, script="HgssRoute29_EastSign")
    )
    say("HgssRoute29_EastSign", "ROUTE 29. NEW BARK TOWN lies to the east.", "SIGN")
    w, h = sizes[NORTH]
    assert (w, h) == (28, 40)
    # Retain the installed northern route/cave and its saves until Route 45
    # is moved with it. Extend the visible 2-tile gate on its existing road.
    values = list(tiles[NORTH])
    donor = shorts(SOURCE / "data/layouts/Route46_hns.bin")
    for y in range(33, 40):
        for x in range(11, 17):
            donor_cell = donor[(y + 6) * 27 + (x - 3)]
            cell = (donor_cell & 0xFC00) | project_cell(donor_cell & 1023)
            if (x, y) in GATE_REAR:
                cell = 0x3000 | (cell & 1023)
            if y >= 35:
                cell = 0x400 | (cell & 1023)
            values[y * w + x] = cell
    # Remove the old direct seam. Keep the signed public route/cave intact.
    for x in range(w):
        values[(h - 1) * w + x] |= 0x400
    layout(NORTH, REAR_ID, w, h, values)
    north["connections"] = [c for c in north["connections"] if c["map"] != m["id"]]
    assert len(north["warp_events"]) == 1
    north["warp_events"].extend(portal(x, y, MAP_ID, 1) for x, y in GATE_REAR)
