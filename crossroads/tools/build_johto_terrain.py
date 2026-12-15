"""Generate Johto's display-only materials. Run after all block and tileset writers.

The backup map includes a strip of each adjacent layout, interpreted using
the *current* bank. Compute every consumer of a cell before allocating ink
or character memory. Shared cells must be drawable identically on both
sides; retain the base drawing where either bank is full.
"""

import argparse
import itertools
import re
import struct
from collections import Counter, defaultdict
from functools import lru_cache

from validate_johto_districts import ROOT, load, registered, tilesets, words
from johto_terrain import cave_art, ground, ruins

OUT = ROOT / 'data/johto_terrain'
HEADER = ROOT / 'src/data/johto_terrain.h'
TYPES = ('MAP_TYPE_CITY', 'MAP_TYPE_ROUTE', 'MAP_TYPE_UNDERGROUND')
# Conservative reserve for all engine animations, transparent fills and doors.
RESERVED = {0, 20, *range(432, 512), *range(736, 740), *range(928, 932), *range(1008, 1024)}
RESERVED.difference_update((*range(474, 478), *range(490, 496), *range(502, 508)))


def to_word(code):
    r, g, b = bytes.fromhex(code)
    return r // 8 | g // 8 << 5 | b // 8 << 10


def packed(rows):
    return bytes.fromhex(''.join(row[i + 1] + row[i] for row in rows for i in range(0, 8, 2)))


@lru_cache(None)
def glyphs(rows):
    assert len(rows) == 16 and all(len(row) == 16 and '0' not in row for row in rows)
    quads = []
    for y in (0, 8):
        for x in (0, 8):
            tile = tuple(line[x : x + 8] for line in rows[y : y + 8])
            quads.append(
                min((packed(ground.flip(tile, u, v)), u << 10 | v << 11) for u in (0, 1) for v in (0, 1))
            )
    return tuple(quads)


@lru_cache(None)
def native_banks():
    h = (ROOT / 'src/data/tilesets/headers.h').read_text()
    graphics = (ROOT / 'src/data/tilesets/graphics.h').read_text() + (ROOT / 'src/graphics.c').read_text()
    paths = {
        k: re.findall(r'INCGFX_U16\("([^"]+)"', v)
        for k, v in re.findall(r'(gTilesetPalettes_\w+)\[\]\[16\]\s*=\s*\{([^}]+)\}', graphics)
    }
    return {
        k: paths[key[1]]
        for k, body in re.findall(r'const struct Tileset (gTileset_\w+)\s*=\s*\{([^}]+)\}', h)
        if (key := re.search(r'\.palettes\s*=\s*(\w+)', body)) and key[1] in paths
    }


@lru_cache(None)
def native(bank, slot):
    path = ROOT / native_banks()[bank][slot]
    return tuple(to_word(bytes(map(int, line.split())).hex()) for line in path.read_text().splitlines()[4:19])


# Ink maps use existing colors on the busiest city sheets. No building,
# sign, door animation or shared palette entry needs to be recolored.
def native_inks(name, kind):
    if kind == 'dust' and name == 'JohtoRoute33':
        return 3, '366ff7885434321'
    if kind == 'links':
        return 3, 'fffffe554321111'
    if kind == 'hedge' and name in ground.DENSE | ground.COMPACT | {
        'AzaleaTown',
        'JohtoRoute33',
        'JohtoRoute29',
    }:
        return 2, '8844332221197a9'
    if name in ('OlivineCity', 'EcruteakCity', 'NewBarkTown', 'CherrygroveCity'):
        if kind == 'grass':
            return 2, '33fdc176599ba99' if name == 'EcruteakCity' else '43fdc176599ba9c'
        if name == 'EcruteakCity':
            return 12, '555555dc4321234'
        if name == 'OlivineCity':
            return 6, '5555555dc32c321'
        if kind == 'dust' and name == 'NewBarkTown':
            return 5, 'ffffff5eedbacb1'
        if name == 'NewBarkTown':
            return 3, '666666edcba4321'
        return 5, 'ffffff5eedbacb1'
    return None


def intervals(space):
    runs = []
    for _, group in itertools.groupby(enumerate(sorted(space)), lambda pair: pair[1] - pair[0]):
        run = [v for _, v in group]
        runs.append((len(run), run[0]))
    return sorted(runs, reverse=True)


class Scene:
    def __init__(self, m, layout):
        self.layout = layout
        self.m = m
        self.name = m['name']
        self.cave = m['map_type'] == 'MAP_TYPE_UNDERGROUND'
        self.w, self.h = layout['width'], layout['height']
        self.width, self.height = self.w + 15, self.h + 14
        self.cells = words(layout['blockdata_filepath'])
        self.pair = layout['primary_tileset'], layout['secondary_tileset']
        self.refs = {i & 1023 for i in self.cells + words(layout['border_filepath'])}
        self.grid = [0] * (self.width * self.height)
        self.palette = {}
        self.chars = {}
        self.painted = Counter()
        self.skipped = Counter()
        self.signs = {(e["x"], e["y"]): e for e in m.get("bg_events") or [] if e["type"] == "sign"}
        self.events = {
            (e['x'], e['y'])
            for key in ('warp_events', 'coord_events', 'bg_events')
            for e in (m.get(key) or [])
        }

    def index(self, x, y):
        return x + 7 + (y + 7) * self.width

    def at(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.cells[y * self.w + x]
        return -1

    def connect(self, world, viewers):
        for edge in self.m['connections'] or []:
            source = world[edge['map']]
            w, h, off = source.w, source.h, edge['offset']
            dx, dy = {'left': (-w, off), 'right': (self.w, off), 'up': (off, -h), 'down': (off, self.h)}[
                edge['direction']
            ]
            for y in range(max(0, -7 - dy), min(h, self.h + 7 - dy)):
                for x in range(max(0, -7 - dx), min(w, self.w + 8 - dx)):
                    self.refs.add(source.at(x, y) & 1023)
                    viewers[source.name, x, y].append((self, self.index(x + dx, y + dy)))

    def setup(self, banks):
        used = RESERVED.copy()
        if 'AlphWorld' in self.pair[0]:
            used.update(range(252, 256))
        self.colors = set()
        self.hedges = set()
        for tile in self.refs:
            _, data, _ = banks[self.pair[tile >> 9]]
            start = (tile & 511) * 8
            refs = data[start : start + 8]
            used.update(r & 1023 for r in refs)
            self.colors.update(r >> 12 for r in refs)
            if tile in (198, 199) and refs == banks['gTileset_General'][1][start : start + 8]:
                self.hedges.add(tile + 1024)
        # A primary range is allowed only on the three isolated gym banks.
        dense = self.name in ground.DENSE
        start = 0 if dense else 512
        free = set(range(start, 1024)) - used
        self.slots = [i for length, offset in intervals(free)[:14] for i in range(offset, offset + length)][
            :200
        ]
        self.pals = sorted(set(range(6, 13)) - self.colors)
        if self.name in ('VioletCity', 'AzaleaTown'):
            slot = 5 if self.name == 'VioletCity' else 4
            assert slot not in self.colors
            self.pals.append(slot)
        self.capacity = len(self.slots)

    def has(self, x, y):
        return self.at(x, y) in self.hedges

    def draw(self, x, y, block):
        if self.cave and (x, y) in self.signs:
            art = cave_art.notice(self.name, block, x, y, self.signs[x, y])
            return ("notice", *art) if art else None
        if (x, y) in self.events:
            return None
        if self.cave:
            art = ruins.pick(self.name, block, x, y, self.at) or cave_art.pick(
                self.name, block, x, y, self.at
            )
            return ('cave', *art) if art else None
        return ground.pick(self.name, block, x, y, self.at, self.has)

    def slot(self, pal, existing):
        if existing is not None and native(self.pair[existing >= 6], existing) == pal:
            return existing
        if pal in self.palette:
            return self.palette[pal]
        if self.pals:
            return self.pals[0]
        return None

    def render(self, pal, slot, quads, block, idx, blocks):
        if slot in self.pals:
            self.pals.remove(slot)
            self.palette[pal] = slot
        refs = []
        for char, flip in quads:
            if char not in self.chars:
                self.chars[char] = self.slots.pop(0)
            refs.append(self.chars[char] | flip | slot << 12)
        key = (block & 1023, *refs, 0, 0, 0, 0)
        assert not self.grid[idx], (self.name, idx)
        self.grid[idx] = blocks.setdefault(key, len(blocks) + 1)


# Along a high-density town, both sides must share the stock turf palette.
# Reserve two plant inks for a feathered transition back into the route.
LIMITED = ground.DENSE | {'AzaleaTown', 'NewBarkTown', 'CherrygroveCity'}
TAPER = {
    'JohtoRoute29',
    'JohtoRoute30',
    'JohtoRoute31',
    'JohtoRoute32',
    'JohtoRoute33',
    'JohtoRoute36',
    'JohtoRoute44',
    'JohtoRoute37',
    'JohtoRoute38',
    'JohtoRoute39',
    'JohtoRoute40',
    'JohtoRoute42',
    'IlexForest',
}


@lru_cache(None)
def ramp(colors):
    near = bytes.fromhex('70c0a0')
    far = bytes.fromhex(colors[3])
    first = bytes((3 * a + b + 2) // 4 for a, b in zip(near, far)).hex()
    second = bytes((a + b + 1) // 2 for a, b in zip(near, far)).hex()
    return (first, *colors[1:5], second, *colors[6:])


def blend(rows, scene, x, y):
    # Work in 8px quarters so the transition follows the underlying bank
    # at corners. Tiny broken edges soften the shift at GBA color depth.
    rows = [list(row.replace('6', '5')) for row in rows]
    for u in (0, 1):
        for v in (0, 1):
            a, b = 2 * x + u, 2 * y + v
            distance = scene.fade.get((a, b), 0)
            if not distance:
                continue
            for j in range(8 * v, 8 * v + 8):
                for i in range(8 * u, 8 * u + 8):
                    if rows[j][i] == '4':
                        skip = (3 * i + 5 * j) % 8
                        rows[j][i] = (
                            ('1' if skip < 6 else '6')
                            if distance == 1
                            else (('6' if skip < 6 else '4') if distance == 2 else ('6' if skip < 2 else '4'))
                        )
    return tuple(''.join(row) for row in rows)


def artwork(scene, block, x, y, copies):
    art = scene.draw(x, y, block)
    if not art:
        return
    kind, colors, rows = art
    original = native_inks(scene.name, kind)
    # Stone and vegetation at restricted city boundaries share native
    # pigments. This also keeps the neighboring bank's draw identical.
    if copies and not original and not scene.cave:
        cities = {t.name for t, _ in copies}
        if cities & LIMITED:
            if kind in ('grass', 'rain'):
                original = native_inks('OlivineCity', 'grass')
            if kind == 'dust' and scene.name == 'JohtoRoute42':
                rows = tuple(
                    a + b
                    for v in (0, 1)
                    for a, b in zip(
                        ground.pavement('links', False, False, 0, v, False),
                        ground.pavement('links', False, False, 1, v, False),
                    )
                )
                original = native_inks('EcruteakCity', 'links')
                kind = 'links'
            if kind in ('dust', 'beach'):
                original = native_inks('CherrygroveCity', 'dust')
            if kind == 'hedge':
                original = native_inks('OlivineCity', 'hedge')
    if original:
        slot, inks = original
        colors = native(scene.pair[slot >= 6], slot)
        table = str.maketrans('123456789abcdef', inks)
        rows = tuple(row.translate(table) for row in rows)
    else:
        slot = None
        if scene.name in TAPER and colors == ground.PALETTE[ground.REGION[scene.name]]:
            colors = ramp(colors)
            if kind in ('grass', 'rain'):
                rows = blend(rows, scene, x, y)
        colors = tuple(map(to_word, colors))
    assert len(colors) == 15
    return kind, colors, slot, glyphs(rows)


def make_world():
    layouts = {l['id']: l for l in load('data/layouts/layouts.json')['layouts']}
    world = {}
    for n in registered(load('data/maps/map_groups.json')):
        m = load(f'data/maps/{n}/map.json')
        if m['map_type'] in TYPES:
            scene = Scene(m, layouts[m['layout']])
            world[m['id']] = scene
    assert len({s.layout['id'] for s in world.values()}) == len(world)
    assert set(ground.REGION) == {s.name for s in world.values() if not s.cave}
    viewers = defaultdict(list)
    banks = dict(tilesets())
    for scene in world.values():
        scene.connect(world, viewers)
        scene.setup(banks)
    for scene in world.values():
        if scene.name in ground.DENSE | {'AzaleaTown'}:
            for edge in scene.m['connections'] or []:
                other = world[edge['map']]
                if scene.pair[0] == other.pair[0]:
                    assert scene.name == 'AzaleaTown' and 4 not in other.colors
    return list(world.values()), viewers


def paint(scenes, viewers):
    blocks = {}
    queue = []
    for s in scenes:
        if s.name in TAPER:
            s.fade = {}
            band = {
                (2 * x + u, 2 * y + v)
                for (owner, x, y), copies in viewers.items()
                if owner == s.name and any(t.name in LIMITED for t, _ in copies)
                for u in (0, 1)
                for v in (0, 1)
            }
            for radius in (1, 2, 3):
                fringe = {
                    (x + i, y + j) for x, y in band for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1))
                } - band
                s.fade.update(dict.fromkeys(fringe, radius))
                band |= fringe
        for i, b in enumerate(s.cells):
            x, y = i % s.w, i // s.w
            copies = viewers.get((s.name, x, y), [])
            art = artwork(s, b, x, y, copies)
            if art:
                queue.append((bool(copies), s, b, x, y, copies, art))
    # Finish the local artwork before considering tiles near a connection.
    for shared, s, b, x, y, copies, (kind, pal, existing, quads) in sorted(queue, key=lambda job: job[0]):
        targets = [(s, s.index(x, y)), *copies]
        planned = []
        for t, index in targets:
            slot = t.slot(pal, existing)
            required = {q for q, _ in quads} - t.chars.keys()
            if slot is None or len(required) > len(t.slots):
                s.skipped[
                    (kind, 'edge' if shared else 'local', t.name, 'color' if slot is None else 'char')
                ] += 1
                break
            planned.append((t, index, slot))
        else:
            for t, index, slot in planned:
                t.render(pal, slot, quads, b, index, blocks)
            s.painted[kind] += 1
    for s in scenes:
        if not s.cave:
            continue
        border = words(s.layout['border_filepath'])
        if not any(ruins.border(s.name, b) for b in border):
            continue
        assert not s.m['connections'] and len(border) == 4
        # Match GetBorderBlockAt's 2x2 phase on the backup map.
        for y in range(s.height):
            for x in range(s.width):
                if 7 <= x < s.w + 7 and 7 <= y < s.h + 7:
                    continue
                b = border[((x + 1) & 1) + 2 * ((y + 1) & 1)]
                colors, rows = ruins.border(s.name, b)
                pal = tuple(map(to_word, colors))
                slot = s.slot(pal, None)
                assert slot is not None
                s.render(pal, slot, glyphs(rows), b, y * s.width + x, blocks)
    return blocks


def u16(seq):
    return struct.pack(f'<{len(seq)}H', *seq)


def export(scenes, blocks):
    data = {
        'blocks': b''.join(u16(k) for k in blocks),
        'grid': bytearray(),
        'tiles': bytearray(),
        'colors': bytearray(),
    }
    header = ['// Generated by crossroads/tools/build_johto_terrain.py.']
    for key in data:
        size = 32 if key == 'tiles' else 16
        header.append(
            f'static const u{size} sTerrain{key.title()}[] = INCBIN_U{size}("data/johto_terrain/{key}.bin");'
        )
    ranges = []
    palettes = []
    records = []
    for s in scenes:
        if not s.chars:
            continue
        r, p = len(ranges), len(palettes)
        byslot = {slot: char for char, slot in s.chars.items()}
        for count, slot in intervals(byslot):
            ranges.append(f'    {{ {slot}, {count}, sTerrainTiles + {len(data["tiles"])//4} }},')
            data['tiles'].extend(b''.join(byslot[slot + i] for i in range(count)))
        for palette, slot in s.palette.items():
            palettes.append(f'    {{ {slot}, sTerrainColors + {len(data["colors"])//2} }},')
            data['colors'].extend(u16((0, *palette)))
        records.append(
            f'    [{s.layout["id"]}] = {{ sTerrainGrid + {len(data["grid"])//2}, '
            f'sTerrainRanges + {r}, sTerrainPalettes + {p}, {s.width}, {s.height}, '
            f'{len(ranges)-r}, {len(palettes)-p} }},'
        )
        data['grid'].extend(u16(s.grid))
    for typename, key, values in [
        ('Range', 'Ranges', ranges),
        ('Palette', 'Palettes', palettes),
        ('Layout', '', records),
    ]:
        symbol = 'sTerrain' + key if key else 'sJohtoTerrain'
        header.extend(['', f'static const struct Terrain{typename} {symbol}[] =', '{', *values, '};'])
    return {HEADER: ('\n'.join(header) + '\n').encode(), **{OUT / (k + '.bin'): v for k, v in data.items()}}


def generate(check=False, verbose=False):
    scenes, viewers = make_world()
    blocks = paint(scenes, viewers)
    for s in scenes:
        if verbose or not s.painted or any(reason[1] == 'local' for reason in s.skipped):
            print(s.name, len(s.chars), s.capacity, len(s.palette), dict(s.painted), dict(s.skipped))
    # Never silently fall back in the middle of a crown, street or border.
    # A new connection/tileset must fit both viewers before it can ship.
    assert all(s.painted and not s.skipped for s in scenes), 'Unpainted terrain; inspect slot budgets'
    assert sum(s.painted['notice'] for s in scenes) == 13, 'Lost underground plaque'
    assert sum(s.painted['outcrop'] for s in scenes) == 12, 'Changed Route 38 pond footprint'
    assert len(blocks) <= 65535, '16-bit terrain index exhausted'
    files = export(scenes, blocks)
    for path, contents in files.items():
        if check:
            assert path.read_bytes() == contents, 'stale terrain: ' + str(path)
        else:
            path.parent.mkdir(exist_ok=True, parents=True)
            if not path.exists() or path.read_bytes() != contents:
                path.write_bytes(contents)
    print(
        'Terrain:',
        sum(bool(s.chars) for s in scenes),
        'layouts,',
        sum(sum(s.painted.values()) for s in scenes),
        'source cells,',
        len(blocks),
        'drawings,',
        sum(len(v) for k, v in files.items() if k != HEADER),
        'bytes of art',
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    generate(args.check, args.verbose)
