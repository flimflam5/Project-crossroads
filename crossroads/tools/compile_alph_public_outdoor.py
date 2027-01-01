"""Pack the reference-built Ruins exterior into Emerald tiles, palette banks and collision."""

from collections import deque
from io import BytesIO
import struct
from pathlib import Path
from PIL import Image

from stage_alph_public_outdoor import scene, water_frame


def pack(words):
    return struct.pack(f"<{len(words)}H", *words)


def compile_scene():
    image, permissions, behaviors, props = scene()
    width, height = image.width // 16, image.height // 16
    assert (width, height) == (40, 64)
    assert len(permissions) == len(behaviors) == width * height
    samples = []
    raw_tiles = {}
    color_sets = set()
    for y in range(0, image.height, 8):
        for x in range(0, image.width, 8):
            b = image.crop((x, y, x + 8, y + 8)).tobytes()
            if b not in raw_tiles:
                colors = tuple(zip(b[::3], b[1::3], b[2::3]))
                s = frozenset(colors)
                raw_tiles[b] = (colors, s)
                color_sets.add(s)
            samples.append(b)
    # Metatiles can select an independent 4-bit palette for each 8×8 cell.
    # Merge compatible palettes without approximating any source RGB color.
    water_frames = [water_frame(i) for i in range(8)]
    water_colors = frozenset(
        c
        for f in water_frames
        for c in (f.get_flattened_data() if hasattr(f, "get_flattened_data") else f.getdata())
    )
    color_sets.add(water_colors)
    banks = sorted(
        (s for s in color_sets if not any(s < t for t in color_sets)),
        key=lambda s: tuple(sorted(s)),
    )
    while True:
        candidates = []
        for j, a in enumerate(banks):
            for k, b in enumerate(banks[:j]):
                shared = len(a & b)
                size = len(a | b)
                if size <= 15:
                    candidates.append((shared / (size + 1), shared, -size, j, k))
        if not candidates:
            break
        j, k = max(candidates)[-2:]
        a, b = banks.pop(j), banks.pop(k)
        banks.append(a | b)
    assert len(banks) <= 13, ("Too many BG palettes", len(banks))
    palettes = [sorted(s) for s in banks]
    maps = [{rgb: i + 1 for i, rgb in enumerate(p)} for p in palettes]
    graphics = [bytes(64)]
    lookup = {bytes(64): 0}
    tilemap = {}
    for b, (colors, which) in raw_tiles.items():
        bank = next(i for i, p in enumerate(banks) if which <= p)
        indices = bytes(maps[bank][c] for c in colors)
        if indices not in lookup:
            lookup[indices] = len(graphics)
            graphics.append(indices)
        tilemap[b] = lookup[indices] | (bank << 12)
    water_bank = next(i for i, bank in enumerate(banks) if water_colors <= bank)
    water_index = len(graphics)
    animation = []
    for n, frame in enumerate(water_frames):
        encoded = bytearray()
        for yy in (0, 8):
            for xx in (0, 8):
                data = bytes(
                    maps[water_bank][c]
                    for c in frame.crop((xx, yy, xx + 8, yy + 8)).get_flattened_data()
                )
                if n == 0:
                    graphics.append(data)
                encoded.extend(
                    data[j] | data[j + 1] << 4 for j in range(0, len(data), 2)
                )
        animation.append(bytes(encoded))
    assert len(graphics) <= 512
    sheet = Image.new("P", (128, ((len(graphics) + 15) // 16) * 8))
    sheet.putpalette(bytes(range(16)) * 48)
    for i, g in enumerate(graphics):
        sheet.paste(Image.frombytes("P", (8, 8), g), ((i % 16) * 8, (i // 16) * 8))
    output = BytesIO()
    sheet.save(output, format="PNG", optimize=False)
    source_gates = {
        (14, 5): 0x64,
        (15, 5): 0x64,
        (31, 36): 0x62,
        (31, 37): 0x62,
        (31, 38): 0x62,
    }
    entrances = {(20, 10), (20, 53), (14, 28), (15, 28), (25, 29)}
    for pt in entrances:
        source_gates[pt] = 0x60
    tiles = []
    meta = {}
    attrs = []
    metatiles = []
    occ = []
    for y in range(height):
        for x in range(width):
            i = y * width + x
            perm = permissions[i]
            block = bool(perm & 0x8000)
            behavior = behaviors[i]
            xy = x, y
            if xy in source_gates:
                behavior = source_gates[xy]
                block = False
            # DS ledges are walkable only in their downhill direction. Keep
            # impassable collision on the GBA jump tiles and map the behavior.
            if perm in (0x8038, 0x803B, 0x803E):
                block = True
            if (x, y) in [(13, 10), (13, 30), (24, 31), (27, 36)]:
                block = True
                behavior = 0
            if xy in source_gates:
                occ.append(xy)
            ids = [
                tilemap[samples[(2 * y + dy) * width * 2 + 2 * x + dx]]
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))
            ]
            if perm == 0x10:
                ids = [(water_bank << 12) | water_index + j for j in range(4)]
            key = tuple(ids + [behavior])
            if key not in meta:
                meta[key] = len(meta)
                metatiles.extend(ids + [0, 0, 0, 0])
                attrs.append(0x1000 | behavior)
            tiles.append(
                (0x0400 if block else 0x1000 if behavior == 0x15 else 0x3000)
                | meta[key]
            )
    assert len(meta) <= 512, ("Too many metatiles", len(meta))
    # Flood the public land component without crossing the inaccessible western
    # overlooks. Their two established, save-compatible pocket maps remain live.
    queue = deque([(15, 6)])
    seen = set(queue)
    occupied = set(occ) | {(19, 28)}
    while queue:
        x, y = queue.popleft()
        for a, b in ((x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)):
            if not 0 <= a < width or not 0 <= b < height or (a, b) in seen | occupied:
                continue
            v = tiles[b * width + a]
            if v & 0xC00 or v >> 12 != 3:
                continue
            seen.add((a, b))
            queue.append((a, b))
    assert {(20, 11), (25, 30), (14, 29), (30, 37)} <= seen
    assert (3, 34) not in seen and (3, 53) not in seen
    mask = bytes(
        0
        if v & 0xC00 or (i % width, i // width) in occupied
        else 2
        if v >> 12 == 1
        else 5
        if (i % width, i // width) in seen
        else 1
        for i, v in enumerate(tiles)
    )
    palettes += [[] for _ in range(16 - len(palettes))]
    pals = []
    for pal in palettes:
        entries = [(0, 0, 0)] + pal + [(0, 0, 0)] * (15 - len(pal))
        pals.append(
            (
                "JASC-PAL\n0100\n16\n"
                + "".join(f"{r} {g} {b}\n" for r, g, b in entries)
            ).encode()
        )
    return dict(
        width=width,
        height=height,
        palettes=pals,
        art=output.getvalue(),
        tiles=tiles,
        attrs=attrs,
        meta=metatiles,
        mask=mask,
        animation=b"".join(animation),
        water_tile=water_index,
        counts=(len(graphics), len(meta), len(banks), len(seen)),
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    v = compile_scene()
    target = args.output
    target.mkdir(exist_ok=True, parents=True)
    for name, data in [
        ("metatiles.bin", pack(v["meta"])),
        ("metatile_attributes.bin", pack(v["attrs"])),
        ("map.bin", pack(v["tiles"])),
        ("tiles.png", v["art"]),
        ("safe_continue.bin", v["mask"]),
        ("water.4bpp", v["animation"]),
    ]:
        (target / name).write_bytes(data)
    for i, pal in enumerate(v["palettes"]):
        (target / f"{i:02}.pal").write_bytes(pal)
    print(
        "Ruins exterior graphics, metatiles, BG palettes, dry recovery cells",
        v["counts"],
    )
