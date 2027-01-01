#!/usr/bin/env python3
"""Render Johto maps from source tilesets. Static art, not emulator frames."""
from __future__ import annotations

import argparse
import functools
import json
import re
import struct
from pathlib import Path

from PIL import Image, ImageDraw

R = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((R / path).read_text())


def tileset_paths():
    headers = (R / "src/data/tilesets/headers.h").read_text()
    met = (R / "src/data/tilesets/metatiles.h").read_text()
    gfx = (R / "src/data/tilesets/graphics.h").read_text() + "\n" + (R / "src/graphics.c").read_text()
    meta_paths = dict(re.findall(r'const u16 (gMetatile\w+)\[\] = INCBIN_U16\("([^"]+)"\)', met))
    tile_paths = dict(re.findall(r'const u32 (gTilesetTiles_\w+)\[\] = INCGFX_U32\("([^"]+)"', gfx))
    pal_paths = dict(re.findall(r'const u16 (gTilesetPalettes_\w+)\[\]\[16\] =\s*\{[^}]*INCBIN_U16\("([^"]+)"', gfx, re.S))
    if not pal_paths:
        pal_paths = dict(re.findall(r'(gTilesetPalettes_\w+).*?INCBIN_U16\("([^"]+)"', gfx, re.S))
    lookup = {}
    for name, body in re.findall(r"const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}", headers, re.S):
        tiles = re.search(r"\.tiles\s*=\s*(\w+)", body)
        pals = re.search(r"\.palettes\s*=\s*(\w+)", body)
        metas = re.search(r"\.metatiles\s*=\s*(\w+)", body)
        attrs = re.search(r"\.metatileAttributes\s*=\s*(\w+)", body)
        if not (tiles and metas and attrs):
            continue
        tile_file = tile_paths.get(tiles[1])
        meta_file = meta_paths.get(metas[1])
        attr_file = meta_paths.get(attrs[1])
        if not (tile_file and meta_file and attr_file):
            continue
        folder = Path(tile_file).parent
        lookup[name] = {
            "tiles": R / tile_file,
            "metatiles": R / meta_file,
            "attributes": R / attr_file,
            "palettes": R / folder / "palettes",
        }
    return lookup


PATHS = None


def palettes(folder: Path):
    banks = []
    for bank in range(16):
        path = folder / f"{bank:02}.pal"
        if not path.exists():
            banks.append([(0, 0, 0)] * 16)
            continue
        lines = path.read_text().splitlines()[3:]
        banks.append([tuple(map(int, line.split())) for line in lines[:16]])
    return banks


class Renderer:
    def __init__(self, primary, secondary):
        global PATHS
        if PATHS is None:
            PATHS = tileset_paths()
        self.primary = PATHS[primary]
        self.secondary = PATHS[secondary]
        self.sheets = [Image.open(self.primary["tiles"]).convert("P"), Image.open(self.secondary["tiles"]).convert("P")]
        self.metas = []
        self.attrs = []
        for bank in (self.primary, self.secondary):
            raw = bank["metatiles"].read_bytes()
            self.metas.append(struct.unpack("<" + str(len(raw) // 2) + "H", raw))
            attr = bank["attributes"].read_bytes()
            self.attrs.append(struct.unpack("<" + str(len(attr) // 2) + "H", attr))
        self.pals = palettes(self.primary["palettes"])[:6] + palettes(self.secondary["palettes"])[6:13]
        while len(self.pals) < 13:
            self.pals.append([(0, 0, 0)] * 16)

    def metatile_count(self, n):
        bank = 0 if n < 512 else 1
        local = n if n < 512 else n - 512
        return local < (len(self.metas[bank]) // 8)

    def attribute(self, n):
        bank = 0 if n < 512 else 1
        local = n if n < 512 else n - 512
        if local >= len(self.attrs[bank]):
            return None
        return self.attrs[bank][local]

    @functools.lru_cache(None)
    def tile(self, n):
        image = Image.new("RGBA", (16, 16))
        if not self.metatile_count(n):
            return image
        bank = 0 if n < 512 else 1
        local = n if n < 512 else n - 512
        words = self.metas[bank][local * 8 : local * 8 + 8]
        sheet_w = [sheet.size[0] // 8 for sheet in self.sheets]
        for j, value in enumerate(words):
            tile_id = value & 1023
            pal = value >> 12
            tile_bank = 0 if tile_id < 512 else 1
            index = tile_id if tile_id < 512 else tile_id - 512
            sheet = self.sheets[tile_bank]
            cols = sheet_w[tile_bank]
            if cols == 0:
                continue
            sx = (index % cols) * 8
            sy = (index // cols) * 8
            if sy + 8 > sheet.size[1] or sx + 8 > sheet.size[0]:
                continue
            part = sheet.crop((sx, sy, sx + 8, sy + 8))
            patch = Image.new("RGBA", (8, 8))
            colors = self.pals[pal] if pal < len(self.pals) else [(255, 0, 255)] * 16
            pixels = []
            for color in part.tobytes():
                pixels.append(colors[color] + (255,) if color else (0, 0, 0, 0))
            patch.putdata(pixels)
            if value & 0x400:
                patch = patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            if value & 0x800:
                patch = patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            image.alpha_composite(patch, ((j % 2) * 8, (j % 4 // 2) * 8))
        return image


def render_map(name, out_dir: Path, collision=False):
    layouts = {row["id"]: row for row in load("data/layouts/layouts.json")["layouts"]}
    header = load(f"data/maps/{name}/map.json")
    layout = layouts[header["layout"]]
    width, height = layout["width"], layout["height"]
    renderer = Renderer(layout["primary_tileset"], layout["secondary_tileset"])
    cells = struct.unpack("<" + str(width * height) + "H", (R / layout["blockdata_filepath"]).read_bytes())
    image = Image.new("RGB", (width * 16, height * 16), (0, 0, 0))
    for i, cell in enumerate(cells):
        tile = renderer.tile(cell & 1023)
        image.paste(tile, ((i % width) * 16, (i // width) * 16), tile)
    out_dir.mkdir(parents=True, exist_ok=True)
    image.save(out_dir / f"{name}.png")
    if collision:
        debug = image.copy()
        draw = ImageDraw.Draw(debug)
        for i, cell in enumerate(cells):
            if cell & 0xC00:
                x, y = (i % width) * 16, (i // width) * 16
                draw.rectangle((x, y, x + 15, y + 15), outline=(180, 40, 40))
        for i, warp in enumerate(header.get("warp_events") or []):
            x, y = warp["x"] * 16, warp["y"] * 16
            draw.rectangle((x, y, x + 15, y + 15), outline="cyan")
            draw.text((x, y), str(i), fill="cyan")
        for obj in header.get("object_events") or []:
            x, y = obj["x"] * 16, obj["y"] * 16
            draw.ellipse((x + 3, y + 3, x + 13, y + 13), fill="yellow")
        debug.save(out_dir / f"{name}-collision.png")
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="build/johto-map-renders")
    parser.add_argument("--collision", action="store_true")
    parser.add_argument("maps", nargs="*")
    args = parser.parse_args()
    names = args.maps
    if not names:
        names = [
            "OlivineCity",
            "OlivineCity_PokemonCenter_1F",
            "NewBarkTown",
            "NewBarkTown_PokemonCenter_1F",
            "CherrygroveCity",
            "CherrygroveCity_PokemonCenter_1F",
            "VioletCity",
            "VioletCity_PokemonCenter_1F",
            "AzaleaTown",
            "AzaleaTown_PokemonCenter_1F",
            "GoldenrodCity",
            "GoldenrodCity_PokemonCenter_1F",
            "EcruteakCity_PokemonCenter_1F",
            "CianwoodCity_PokemonCenter_1F",
            "MahoganyTown_PokemonCenter_1F",
            "BlackthornCity_PokemonCenter_1F",
            "JohtoRoute32_PokemonCenter_1F",
        ]
    out = R / args.output
    for name in names:
        render_map(name, out, collision=args.collision)
        print(name)
    print("wrote", out)


if __name__ == "__main__":
    main()
