#!/usr/bin/env python3
"""Render scoped Johto maps with a collision overlay for visual QA.

SUPERSEDED by the separate pret/pokecrystal Johto map port.
"""

from __future__ import annotations

import argparse
import functools
import json
import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw

from johto_original_maps import registered
from johto_scope_maps import scoped_names

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


def words_file(path):
    data = (ROOT / path).read_bytes()
    return struct.unpack(f"<{len(data) // 2}H", data)


def parse_resources():
    headers = (ROOT / "src/data/tilesets/headers.h").read_text()
    graphics = (ROOT / "src/data/tilesets/graphics.h").read_text() + "\n" + (ROOT / "src/graphics.c").read_text()
    met = (ROOT / "src/data/tilesets/metatiles.h").read_text()
    tiles = dict(re.findall(r'gTilesetTiles_(\w+)\[\] = INCGFX_U32\("([^"]+)"', graphics))
    palettes = {}
    for name, body in re.findall(r"gTilesetPalettes_(\w+)\[\]\[16\]\s*=\s*\{([^}]+)\}", graphics, re.S):
        palettes[name] = re.findall(r'INCGFX_U16\("([^"]+)"', body)
    metatiles = dict(re.findall(r'gMetatiles_(\w+)\[\] = INCBIN_U16\("([^"]+)"\)', met))
    attrs = dict(re.findall(r'gMetatileAttributes_(\w+)\[\] = INCBIN_U16\("([^"]+)"\)', met))
    banks = {}
    for symbol, body in re.findall(r"const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}", headers, re.S):
        tile_sym = re.search(r"\.tiles\s*=\s*gTilesetTiles_(\w+)", body)
        pal_sym = re.search(r"\.palettes\s*=\s*gTilesetPalettes_(\w+)", body)
        meta_sym = re.search(r"\.metatiles\s*=\s*gMetatiles_(\w+)", body)
        attr_sym = re.search(r"\.metatileAttributes\s*=\s*gMetatileAttributes_(\w+)", body)
        if not (tile_sym and pal_sym and meta_sym and attr_sym):
            continue
        tile_path = tiles.get(tile_sym.group(1))
        pal_paths = palettes.get(pal_sym.group(1))
        meta_path = metatiles.get(meta_sym.group(1))
        attr_path = attrs.get(attr_sym.group(1))
        if tile_path and pal_paths and meta_path and attr_path:
            banks[symbol] = dict(tiles=tile_path, palettes=pal_paths, metatiles=meta_path, attributes=attr_path)
    return banks


@functools.lru_cache(None)
def sheet(path):
    return Image.open(ROOT / path).convert("P")


@functools.lru_cache(None)
def palette(path):
    lines = (ROOT / path).read_text().splitlines()[3:]
    colors = []
    for line in lines:
        r, g, b = (int(v) for v in line.split())
        colors.append((r, g, b))
    while len(colors) < 16:
        colors.append((0, 0, 0))
    return colors


class Renderer:
    def __init__(self):
        self.banks = parse_resources()
        groups = load("data/maps/map_groups.json")
        self.locations = registered(groups)
        self.maps = {n: load(f"data/maps/{n}/map.json") for n in self.locations}
        self.layouts = {l["id"]: l for l in load("data/layouts/layouts.json")["layouts"]}

    def metatile_image(self, primary, secondary, metatile_id):
        bank_name = primary if metatile_id < 512 else secondary
        bank = self.banks[bank_name]
        local = metatile_id if metatile_id < 512 else metatile_id - 512
        metas = words_file(bank["metatiles"])
        tiles = metas[local * 8 : local * 8 + 8]
        image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        primary_sheet = sheet(self.banks[primary]["tiles"])
        secondary_sheet = sheet(self.banks[secondary]["tiles"])
        pals = [palette(p) for p in self.banks[primary]["palettes"]]
        # Secondary palettes occupy slots 6-12 typically; banks store 16 palettes each.
        secondary_pals = [palette(p) for p in self.banks[secondary]["palettes"]]
        for j, value in enumerate(tiles):
            tile_index = value & 1023
            source_sheet = primary_sheet if tile_index < 512 else secondary_sheet
            local_tile = tile_index if tile_index < 512 else tile_index - 512
            sx, sy = (local_tile % 16) * 8, (local_tile // 16) * 8
            crop = source_sheet.crop((sx, sy, sx + 8, sy + 8))
            pal_id = value >> 12
            pal = pals[pal_id] if pal_id < 6 else secondary_pals[pal_id]
            rgba = []
            for index in crop.tobytes():
                if index == 0:
                    rgba.append((0, 0, 0, 0))
                else:
                    rgba.append(pal[index] + (255,))
            tile = Image.new("RGBA", (8, 8))
            tile.putdata(rgba)
            if value & 0x400:
                tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            if value & 0x800:
                tile = tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            dx = (j % 4) % 2 * 8
            dy = (j % 4) // 2 * 8
            if j >= 4:
                # Top layer drawn over bottom; keep both for overview.
                image.alpha_composite(tile, (dx, dy))
            else:
                image.paste(tile, (dx, dy), tile)
        return image

    def render(self, name, overlay=True):
        header = self.maps[name]
        layout = self.layouts[header["layout"]]
        w, h = layout["width"], layout["height"]
        cells = words_file(layout["blockdata_filepath"])
        image = Image.new("RGBA", (w * 16, h * 16), (0, 0, 0, 255))
        cache = {}
        for i, cell in enumerate(cells):
            mid = cell & 1023
            if mid not in cache:
                try:
                    cache[mid] = self.metatile_image(layout["primary_tileset"], layout["secondary_tileset"], mid)
                except Exception:
                    cache[mid] = Image.new("RGBA", (16, 16), (255, 0, 255, 255))
            image.paste(cache[mid], ((i % w) * 16, (i // w) * 16), cache[mid])
        if overlay:
            draw = ImageDraw.Draw(image, "RGBA")
            for i, cell in enumerate(cells):
                x, y = (i % w) * 16, (i // w) * 16
                if cell & 0xC00:
                    draw.rectangle((x, y, x + 15, y + 15), fill=(220, 30, 30, 70))
            for warp in header["warp_events"]:
                x, y = warp["x"] * 16, warp["y"] * 16
                draw.rectangle((x, y, x + 15, y + 15), outline=(0, 255, 255, 255))
            for obj in header["object_events"]:
                x, y = obj["x"] * 16, obj["y"] * 16
                draw.ellipse((x + 3, y + 3, x + 12, y + 12), fill=(255, 220, 0, 180))
        return image.convert("RGB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("/tmp/johto-scope-renders"))
    parser.add_argument("--map")
    args = parser.parse_args()
    renderer = Renderer()
    names = [args.map] if args.map else scoped_names(renderer.locations)
    args.output.mkdir(parents=True, exist_ok=True)
    missing = []
    for name in names:
        layout = renderer.layouts[renderer.maps[name]["layout"]]
        for key in ("primary_tileset", "secondary_tileset"):
            if layout[key] not in renderer.banks:
                missing.append((name, layout[key]))
        image = renderer.render(name)
        image.save(args.output / f"{name}.png")
        print("rendered", name, image.size)
    if missing:
        print("missing tileset resources:")
        for item in missing:
            print(" ", item)


if __name__ == "__main__":
    main()
