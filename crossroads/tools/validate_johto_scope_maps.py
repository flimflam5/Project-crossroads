#!/usr/bin/env python3
"""Warp, door, reachability and seam checks for the Johto repair scope.

SUPERSEDED: Johto maps are being replaced by a separate pret/pokecrystal port.
This draft checker was saved mid-audit and is not wired into CI. Several
reported failures are known false positives (dynamic warps, gate arrival
aliases, closed Ecruteak facades). Do not treat a failing run as a release gate.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
from collections import deque
from pathlib import Path

from johto_original_maps import registered
from johto_scope_maps import scoped_names
from johto_movement import next_position

ROOT = Path(__file__).resolve().parents[2]

# Behaviors that legitimately host a warp event.
WARP_BEHAVIORS = {
    0x0D,  # MB_BATTLE_PYRAMID_WARP
    0x0E,  # MB_MOSSDEEP_GYM_WARP
    0x1B,  # MB_STAIRS_OUTSIDE_ABANDONED_SHIP
    0x1C,  # MB_SHOAL_CAVE_ENTRANCE
    0x2D,  # MB_LAVARIDGE_GYM_B1F_WARP
    0x60,  # MB_NON_ANIMATED_DOOR
    0x61,  # MB_LADDER
    0x62,  # MB_EAST_ARROW_WARP
    0x63,  # MB_WEST_ARROW_WARP
    0x64,  # MB_NORTH_ARROW_WARP
    0x65,  # MB_SOUTH_ARROW_WARP
    0x66,  # MB_CRACKED_FLOOR_HOLE
    0x67,  # MB_AQUA_HIDEOUT_WARP
    0x68,  # MB_LAVARIDGE_GYM_1F_WARP
    0x69,  # MB_ANIMATED_DOOR
    0x6A,  # MB_UP_ESCALATOR
    0x6B,  # MB_DOWN_ESCALATOR
    0x6C,  # MB_WATER_DOOR
    0x6D,  # MB_WATER_SOUTH_ARROW_WARP
    0x6E,  # MB_DEEP_SOUTH_WARP
    0x8B,  # MB_SECRET_BASE_BREAKABLE_DOOR
    0xA0,  # MB_SKY_PILLAR_CLOSED_DOOR
    0xA1,  # MB_UP_RIGHT_STAIR_WARP
    0xA2,  # MB_UP_LEFT_STAIR_WARP
    0xA3,  # MB_DOWN_RIGHT_STAIR_WARP
    0xA4,  # MB_DOWN_LEFT_STAIR_WARP
}

# Outdoor animated doors are entered from the tile in front, so the leaf is solid.
SOLID_OK_BEHAVIORS = {0x69, 0x0D, 0x0E, 0x67, 0x68, 0x8B, 0xA0}

WATER_BEHAVIORS = {0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x2A, 0x2B}


def load(path):
    return json.loads((ROOT / path).read_text())


def words(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


def tileset_attrs():
    headers = (ROOT / "src/data/tilesets/headers.h").read_text()
    met = (ROOT / "src/data/tilesets/metatiles.h").read_text()
    paths = dict(re.findall(r'const u16 (gMetatileAttributes_\w+)\[\] = INCBIN_U16\("([^"]+)"\)', met))
    lookup = {}
    for name, body in re.findall(r"const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}", headers, re.S):
        match = re.search(r"\.metatileAttributes\s*=\s*(\w+)", body)
        if match and match.group(1) in paths:
            lookup[name] = words(paths[match.group(1)])
    return lookup


class Audit:
    def __init__(self):
        groups = load("data/maps/map_groups.json")
        self.locations = registered(groups)
        self.names = scoped_names(self.locations)
        self.maps = {n: load(f"data/maps/{n}/map.json") for n in self.locations}
        self.ids = {m["id"]: n for n, m in self.maps.items()}
        self.layouts = {l["id"]: l for l in load("data/layouts/layouts.json")["layouts"]}
        self.attrs = tileset_attrs()
        self.raw = {}
        self.sizes = {}
        for name in self.locations:
            layout = self.layouts[self.maps[name]["layout"]]
            w, h = layout["width"], layout["height"]
            self.sizes[name] = (w, h)
            cells = words(layout["blockdata_filepath"])
            assert len(cells) == w * h, (name, "blockdata size")
            self.raw[name] = cells
        self.failures = []

    def fail(self, *parts):
        self.failures.append(parts)

    def tile(self, name, x, y):
        w, h = self.sizes[name]
        if not (0 <= x < w and 0 <= y < h):
            return None
        return self.raw[name][y * w + x]

    def attr(self, name, x, y):
        tile = self.tile(name, x, y)
        if tile is None:
            return None
        layout = self.layouts[self.maps[name]["layout"]]
        mid = tile & 1023
        bank = layout["primary_tileset"] if mid < 512 else layout["secondary_tileset"]
        table = self.attrs.get(bank)
        if table is None:
            return None
        index = mid if mid < 512 else mid - 512
        if index >= len(table):
            return None
        return table[index]

    def behavior(self, name, x, y):
        attr = self.attr(name, x, y)
        return None if attr is None else attr & 255

    def collision(self, name, x, y):
        tile = self.tile(name, x, y)
        return None if tile is None else (tile >> 10) & 3

    def actors(self, name):
        return {(o["x"], o["y"]) for o in self.maps[name]["object_events"]}

    def check_warps(self):
        for name in self.names:
            header = self.maps[name]
            w, h = self.sizes[name]
            warps = header["warp_events"]
            for index, warp in enumerate(warps):
                x, y = warp["x"], warp["y"]
                if not (0 <= x < w and 0 <= y < h):
                    self.fail(name, "warp out of bounds", index, x, y)
                    continue
                dest_name = self.ids.get(warp["dest_map"])
                if dest_name is None:
                    self.fail(name, "warp destination missing", warp)
                    continue
                dest_warps = self.maps[dest_name]["warp_events"]
                dest_index = int(warp["dest_warp_id"])
                if dest_index == 127:
                    continue  # dynamic warp
                if not (0 <= dest_index < len(dest_warps)):
                    self.fail(name, "dest warp index missing", index, dest_name, dest_index)
                    continue
                back = dest_warps[dest_index]
                if back["dest_map"] != header["id"]:
                    self.fail(name, "return warp mismatch", index, dest_name, dest_index, back)
                behavior = self.behavior(name, x, y)
                collision = self.collision(name, x, y)
                coord = any(q["x"] == x and q["y"] == y for q in header.get("coord_events") or [])
                if behavior not in WARP_BEHAVIORS and not coord:
                    self.fail(name, "warp without door/stair behavior", index, x, y, hex(behavior or 0))
                if collision and behavior not in SOLID_OK_BEHAVIORS:
                    self.fail(name, "warp lands on solid tile", index, x, y, collision, hex(behavior or 0))
                # Return landing should be walkable unless it is itself an animated door.
                bx, by = back["x"], back["y"]
                if dest_name in self.sizes:
                    back_col = self.collision(dest_name, bx, by)
                    back_beh = self.behavior(dest_name, bx, by)
                    if back_col and back_beh not in SOLID_OK_BEHAVIORS:
                        self.fail(name, "return warp lands on solid tile", dest_name, dest_index, bx, by)

    def check_door_metatiles(self):
        """Every animated/non-animated door metatile on a scoped map should host a warp."""
        door_behaviors = {0x60, 0x69, 0x6C}
        for name in self.names:
            w, h = self.sizes[name]
            warp_cells = {(e["x"], e["y"]) for e in self.maps[name]["warp_events"]}
            for y in range(h):
                for x in range(w):
                    behavior = self.behavior(name, x, y)
                    if behavior in door_behaviors and (x, y) not in warp_cells:
                        self.fail(name, "door metatile without warp", x, y, hex(behavior))

    def walkable(self, name, x, y, doors):
        tile = self.tile(name, x, y)
        if tile is None:
            return False
        if (x, y) in doors:
            return True
        return (tile & 0xC00) == 0

    def flood(self, name, starts):
        w, h = self.sizes[name]
        doors = {(e["x"], e["y"]) for e in self.maps[name]["warp_events"]}
        actors = self.actors(name)
        seen = set()
        todo = deque()
        for x, y in starts:
            if 0 <= x < w and 0 <= y < h and self.walkable(name, x, y, doors):
                seen.add((x, y))
                todo.append((x, y))
        while todo:
            x, y = todo.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                step = next_position(x, y, dx, dy, lambda a, b: self.behavior(name, a, b))
                if step is None:
                    continue
                xx, yy = step
                if not (0 <= xx < w and 0 <= yy < h) or (xx, yy) in seen:
                    continue
                if (xx, yy) in actors and (xx, yy) not in doors:
                    continue
                if not self.walkable(name, xx, yy, doors):
                    continue
                seen.add((xx, yy))
                todo.append((xx, yy))
        return seen

    def check_reachability(self):
        for name in self.names:
            header = self.maps[name]
            starts = [(e["x"], e["y"]) for e in header["warp_events"]]
            for conn in header.get("connections") or []:
                w, h = self.sizes[name]
                direction = conn["direction"]
                if direction in ("up", "down"):
                    y = 0 if direction == "up" else h - 1
                    starts.extend((x, y) for x in range(w) if self.collision(name, x, y) == 0)
                else:
                    x = 0 if direction == "left" else w - 1
                    starts.extend((x, y) for y in range(h) if self.collision(name, x, y) == 0)
            if not starts:
                # Isolated interior with no warps is unusual; skip flood.
                continue
            seen = self.flood(name, starts)
            for index, warp in enumerate(header["warp_events"]):
                if (warp["x"], warp["y"]) not in seen:
                    self.fail(name, "unreachable warp", index, warp["x"], warp["y"])
            for obj in header["object_events"]:
                x, y = obj["x"], obj["y"]
                approaches = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2))]
                if not any(cell in seen for cell in approaches) and (x, y) not in seen:
                    self.fail(name, "unreachable object", obj.get("script"), x, y)
            for bg in header.get("bg_events") or []:
                x, y = bg["x"], bg["y"]
                approaches = [(x + dx, y + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 0))]
                if not any(cell in seen for cell in approaches):
                    self.fail(name, "unreachable sign", bg.get("script"), x, y)

    def check_seams(self):
        for name in self.names:
            header = self.maps[name]
            w, h = self.sizes[name]
            for conn in header.get("connections") or []:
                dest = self.ids.get(conn["map"])
                if dest is None:
                    self.fail(name, "connection destination missing", conn)
                    continue
                reverse = {"up": "down", "down": "up", "left": "right", "right": "left"}[conn["direction"]]
                back = dict(map=header["id"], direction=reverse, offset=-conn["offset"])
                if back not in (self.maps[dest].get("connections") or []):
                    self.fail(name, "connection not reciprocal", conn)
                dw, dh = self.sizes[dest]
                matched = []
                walk_mismatch = []
                for t in range(w if conn["direction"] in ("up", "down") else h):
                    x, y = (
                        (t, 0) if conn["direction"] == "up"
                        else (t, h - 1) if conn["direction"] == "down"
                        else (0, t) if conn["direction"] == "left"
                        else (w - 1, t)
                    )
                    xx, yy = (
                        (t - conn["offset"], dh - 1) if conn["direction"] == "up"
                        else (t - conn["offset"], 0) if conn["direction"] == "down"
                        else (dw - 1, t - conn["offset"]) if conn["direction"] == "left"
                        else (0, t - conn["offset"])
                    )
                    if not (0 <= xx < dw and 0 <= yy < dh):
                        continue
                    left, right = self.tile(name, x, y), self.tile(dest, xx, yy)
                    left_walk = (left & 0xC00) == 0
                    right_walk = (right & 0xC00) == 0
                    if left_walk != right_walk:
                        walk_mismatch.append((t, (x, y), (xx, yy), left_walk, right_walk))
                    if left_walk and right_walk and (left >> 12) == (right >> 12):
                        matched.append(t)
                if not matched:
                    self.fail(name, "no walkable elevation-matched seam", dest, conn)
                if walk_mismatch:
                    self.fail(name, "seam collision mismatch", dest, conn["direction"], walk_mismatch[:12], len(walk_mismatch))

    def run(self):
        self.check_warps()
        self.check_door_metatiles()
        self.check_reachability()
        self.check_seams()
        return self.failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    audit = Audit()
    failures = audit.run()
    payload = {
        "maps": audit.names,
        "map_count": len(audit.names),
        "failure_count": len(failures),
        "failures": [list(map(str, item)) for item in failures],
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(payload, indent=2) + "\n")
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Scoped maps: {len(audit.names)}")
        if failures:
            print(f"FAILURES: {len(failures)}")
            for item in failures:
                print(" -", item)
            raise SystemExit(1)
        print("Warp reciprocity, door behaviors, reachability and seams: PASS")


if __name__ == "__main__":
    main()
