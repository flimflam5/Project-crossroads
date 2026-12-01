"""Render the two HGSS outdoor cells for the Ruins of Alph with credited GBA art."""

from collections import deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "crossroads/donor/hns-ruins-outside"
REFERENCE = ROOT / "crossroads/hgss/canonical_events/ruins-public-geometry.json"
WIDTH, HEIGHT = 32, 64


def words(path):
    data = path.read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


def water_frame(index):
    water = (
        Image.open(ROOT / f"data/tilesets/primary/general/anim/water/{index}.png")
        .convert("RGB")
        .crop((0, 0, 16, 16))
    )
    wave = water.point(lambda c: int(c * 0.45 + 50))
    return Image.blend(wave, Image.new("RGB", (16, 16), (98, 165, 220)), 0.55)


def scene():
    refs = json.loads(REFERENCE.read_text())
    assert refs["header_id"] == 113 and [
        (c["cell"], c["model"]) for c in refs["cells"]
    ] == [([13, 8], 30), ([13, 9], 31)]
    assert refs["terrain"] == "33105ab54c804a33503fb52db0ffa93a4d38191a"
    perms = sum([c["permissions"] for c in refs["cells"]], [])
    props = sum([c["props"] for c in refs["cells"]], [])
    hashes = json.loads((SOURCE / "source-sha256.json").read_text())
    for f, expected in hashes["files"].items():
        assert hashlib.sha256((SOURCE / f).read_bytes()).hexdigest() == expected
    donor = SOURCE / "data"
    pr = donor / "tilesets/primary/johto_north_east_hns"
    sec = donor / "tilesets/secondary/ruins_of_alph_outside_hns"
    d = words(donor / "layouts/RuinsOfAlph_Outside_hns/map.bin")
    metas = [words(t / "metatiles.bin") for t in (pr, sec)]
    sheets = [Image.open(t / "tiles.png") for t in (pr, sec)]
    pals = {
        i: [tuple(map(int, row.split())) for row in f.read_text().splitlines()[3:19]]
        for i in range(16)
        if (f := (pr if i < 7 else sec) / f"palettes/{i:02}.pal").exists()
    }

    @lru_cache(None)
    def tile(mid, foreground_only=False):
        slot = int(mid >= 640)
        mid -= 640 * slot
        pix = (
            Image.new("RGBA", (16, 16))
            if foreground_only
            else Image.new("RGB", (16, 16))
        )
        out = pix.load()
        for j, a in enumerate(metas[slot][mid * 8 : mid * 8 + 8]):
            if foreground_only and j < 4:
                continue
            z = a & 1023
            k = int(z >= 640)
            z -= 640 * k
            for v in range(8):
                for u in range(8):
                    ink = sheets[k].getpixel(
                        (
                            z % 16 * 8 + (7 - u if a & 1024 else u),
                            z // 16 * 8 + (7 - v if a & 2048 else v),
                        )
                    )
                    if ink:
                        out[j % 2 * 8 + u, j % 4 // 2 * 8 + v] = pals[a >> 12][ink]
        return pix

    raster = Image.new("RGB", (WIDTH * 16, HEIGHT * 16))
    behavior = [0] * 2048

    def put(x, y, mid):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            raster.paste(tile(mid), (x * 16, y * 16))

    def src(x, y):
        return d[46 * y + x] & 1023

    def perm(x, y):
        return perms[y * WIDTH + x] if 0 <= x < WIDTH and 0 <= y < HEIGHT else 0x8000

    lonely = set()
    remaining = {(i % WIDTH, i // WIDTH) for i, v in enumerate(perms) if v == 0x8000}
    while remaining:
        seed = remaining.pop()
        queue = deque([seed])
        cluster = {seed}
        while queue:
            ax, ay = queue.popleft()
            for spot in ((ax - 1, ay), (ax + 1, ay), (ax, ay - 1), (ax, ay + 1)):
                if spot in remaining:
                    remaining.remove(spot)
                    cluster.add(spot)
                    queue.append(spot)
        if len(cluster) <= 5:
            lonely.update(cluster)
    floor = tile(0xD9)
    road = floor.point(lambda c: min(255, int(c * 0.70 + 77)))
    boulder = Image.new("RGB", (32, 32))
    for i, mid in enumerate((0x80, 0x82, 0x90, 0x92)):
        boulder.paste(tile(mid), (i % 2 * 16, i // 2 * 16))
    pebble = boulder.resize((16, 16), Image.Resampling.NEAREST)
    # Original DS path, undergrowth, cliffs, groves and pools. Buildings are
    # painted separately from registered scenery models at their real origins.
    wave = water_frame(0)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            v = perm(x, y)
            b = v & 255
            if v == 0x8006:
                left = x
                while left > 0 and perm(left - 1, y) == v:
                    left -= 1
                side = (x - left) % 2
                mid = (
                    0x022
                    if perm(x, y + 1) != v
                    else 0x00E
                    if perm(x, y - 1) != v
                    else 0x014
                    if y % 2
                    else 0x01C
                ) + side
            elif (x, y) in lonely:
                mid = 0xD9
            elif v == 0x8000:
                edges = [
                    not perm(xx, yy) & 0x8000
                    for xx, yy in ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y))
                ]
                south, north, west, east = edges
                mid = (
                    0x0B0
                    if south and west
                    else 0x0B3
                    if south and east
                    else 0x07C
                    if south
                    else 0x080
                    if north and west
                    else 0x082
                    if north and east
                    else 0x081
                    if north
                    else 0x088
                    if west
                    else 0x092
                    if east
                    else 0x071
                )
            elif v == 0x10:
                mid = 0x1A1
                behavior[y * WIDTH + x] = 0x15
            elif v == 2:
                mid = 0x00D
                behavior[y * WIDTH + x] = 2
            elif b in (0x38, 0x3B, 0x3E):
                mid = 0x082 if b == 0x38 else 0x0B3 if b == 0x3E else 0x0B0
                behavior[y * WIDTH + x] = 0x38 if b == 0x38 else 0x3B
            elif v in (0x600, 0x66C, 0x66E):
                mid = 0x199
            else:
                mid = 0x0D9
            put(x, y, mid)
            if v in (0x600, 0x66C, 0x66E):
                raster.paste(road, (x * 16, y * 16))
            if v == 0x10:
                raster.paste(wave, (x * 16, y * 16))
            if (x, y) in lonely:
                raster.paste(pebble, (x * 16, y * 16))

    # Stone construction in HGSS is slate and ochre. Recolor the donor's
    # yellow lintels locally, preserving the original columns and doors.
    def ruin(dx, dy, w, h, opening):
        for j in range(h):
            sy = (0, 0, 1, 2, 3)[j] if h == 5 else j
            for i in range(w):
                center = i in (
                    {w // 2 - 1, w // 2} if opening == "double" else {w // 2}
                )
                sx = 0 if i == 0 else 2 if i == w - 1 else 1
                mid = src(20 + sx, 18 + sy)
                if sy >= 2 and not center and i not in (0, w - 1):
                    mid = src(20 if i < w // 2 else 22, 18 + sy)
                if sy == 3 and center and not opening:
                    mid = 0x326
                if sy == 2 and center and not opening:
                    mid = 0x31E
                art = tile(mid).copy()
                px = art.load()
                for b in range(16):
                    for a in range(16):
                        red, green, blue = px[a, b]
                        if red > blue + 18 and green > blue + 6:
                            lum = (red + green) // 2
                            px[a, b] = (
                                int(lum * 0.75),
                                int(lum * 0.75),
                                int(lum * 0.56),
                            )
                if not opening and (i, j) in ((0, 0), (w - 1, 0)):
                    leaves = tile(0x00D, True)
                    art.paste(leaves, (0, 0), leaves)
                # Several HGSS models are roofless shells with walkable breaks.
                # Draw every break as sand so Joe is never hidden by a wall.
                if not opening and not perm(dx + i, dy + j) & 0x8000:
                    raster.paste(floor, ((dx + i) * 16, (dy + j) * 16))
                    continue
                if not opening and center and sy >= 2:
                    stone = ImageDraw.Draw(art)
                    stone.rectangle(
                        (1, 0, 14, 15), fill=(102, 104, 79), outline=(68, 73, 57)
                    )
                    for yy in (3, 9, 15):
                        stone.line((2, yy, 13, yy), fill=(76, 80, 60))
                        stone.line(
                            (5 if yy % 2 else 10, yy - 4, 5 if yy % 2 else 10, yy),
                            fill=(82, 85, 66),
                        )
                raster.paste(art, ((dx + i) * 16, (dy + j) * 16))

    for model, x, z in props:
        x = int(x)
        y = int(z)
        if model == 157:
            ruin(x - 2, y - 2, 5, 5, "single")
        elif model == 154:
            ruin(x - 3, y - 2, 6, 5, "double")
        elif model in (155, 156, 158, 159, 160, 161, 162, 163):
            ruin(x - 2, y - 2, 5, 5, None)
    # Use the existing GBA facade with a blue roof to match the HGSS research
    # building. Its single door is aligned with the source's (25,29) anchor.
    house = Image.open(ROOT / "crossroads/hgss/art/olivine/house-native.png")
    pal = house.getpalette()
    for index in (4, 5, 6, 7, 8, 9, 10, 12):
        red, g, blue = pal[index * 3 : index * 3 + 3]
        pal[index * 3 : index * 3 + 3] = [red, int(g * 0.73), min(255, int(g * 1.27))]
    house.putpalette(pal)
    raster.paste(
        house.convert("RGB"),
        (24 * 16, 26 * 16),
        Image.frombytes(
            "L", house.size, bytes(255 if v else 0 for v in house.tobytes())
        ),
    )
    for model, x, z in props:
        if model == 31:
            sign = tile(3, True)
            raster.paste(sign, (int(x) * 16, int(z) * 16), sign)
    for x, y in [(3, 33), (3, 52)]:
        for row in range(2):
            for col in range(3):
                put(x + col - 1, y + row - 1, src(12 + col, 24 + row))
    # Both source north leaves share the gate roof. The east gate is shown
    # side-on at the map edge, with three GBA aisle cells for existing saves.
    for y in range(6):
        for x in range(6):
            put(12 + x, y, src(18 + (x if x < 3 else x - 1), 1 + y))
    padded = Image.new("RGB", ((WIDTH + 8) * 16, HEIGHT * 16))
    padded.paste(raster)
    collision = []
    behaviors = []
    for y in range(HEIGHT):
        collision.extend(perms[y * WIDTH : y * WIDTH + WIDTH] + [0x8006] * 8)
        behaviors.extend(behavior[y * WIDTH : y * WIDTH + WIDTH] + [0] * 8)
        for x in range(WIDTH, WIDTH + 8):
            padded.paste(tile((0x014 if y % 2 else 0x01C) + x % 2), (x * 16, y * 16))
    for row in range(6):
        for col in range(8):
            padded.paste(
                tile(src(38 + col, 23 + row)), ((31 + col) * 16, (34 + row) * 16)
            )
    for y in (36, 37, 38):
        padded.paste(road, (31 * 16, y * 16))
        collision[y * (WIDTH + 8) + 31] = 0x66C
    return padded, collision, behaviors, props


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--preview", type=Path, required=True)
    args = p.parse_args()
    scene()[0].save(args.preview)
