#!/usr/bin/env python3
"""Audit Johto terrain from the linked GBA, independent of the generator.

From the project root, after building:
    python3 crossroads/tools/verify_johto_terrain.py
Use --game DIR for a folder containing pokeemerald.gba and pokeemerald.elf.
The default also checks current source binaries. --linked-only is for an
earlier build with the same map names. This is a static test of unshaded
GBA ink and allocations, not an emulator, weather or walkability test.
"""

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path

ROM = 0x08000000
# VRAM character offsets reserved by the field, door and animation code.
ANIMATIONS = {
    'General': {*range(432, 462), *range(464, 474), *range(480, 490), *range(496, 502), *range(508, 512)},
    'AlphWorld': set(range(252, 256)),
    'Cave': set(range(928, 932)),
    'Slateport': set(range(736, 740)),
}


class Image:
    def __init__(self, gba, elf, source):
        self.data = gba.read_bytes()
        self.source = source
        linked = elf.read_bytes()
        assert linked[:6] == b'\x7fELF\x01\x01', 'Expected little-endian ELF32'
        (phoff,) = struct.unpack_from('<I', linked, 28)
        size, count = struct.unpack_from('<HH', linked, 42)
        total = 0
        for i in range(count):
            kind, start, _, address, length = struct.unpack_from('<5I', linked, phoff + i * size)
            if kind == 1 and length:
                assert self.read(address, length) == linked[start : start + length], (
                    'ROM differs from ELF LOAD segment',
                    i,
                    hex(address),
                )
                total += length
        assert total > 0, 'No LOAD segments'

        nm = shutil.which('arm-none-eabi-nm') or 'nm'
        self.addr, self.size = {}, {}
        for line in subprocess.check_output([nm, '-S', elf], text=True).splitlines():
            parts = line.split()
            if len(parts) < 3 or not parts[0].startswith('0'):
                continue
            name = parts[-1]
            address = int(parts[0], 16)
            if ROM <= address < ROM + len(self.data):
                self.addr[name] = address
                if len(parts) == 4:
                    self.size[address] = int(parts[1], 16)
        self.reserved = {self.addr['InitTilesetAnim_' + k] & ~1: v for k, v in ANIMATIONS.items()}
        self.reserved[0] = set()
        self.tables = {}
        for key, width in (
            ('Blocks', 18),
            ('Grid', 2),
            ('Tiles', 32),
            ('Colors', 32),
            ('Ranges', 8),
            ('Palettes', 8),
            ('Layouts', 20),
        ):
            base = self.addr['sJohtoTerrain' if key == 'Layouts' else 'sTerrain' + key]
            length = self.size[base]
            assert length and length % width == 0, (key, length)
            self.tables[key] = (base, width, length // width)
            if source and key in ('Blocks', 'Grid', 'Tiles', 'Colors'):
                path = source / 'data/johto_terrain' / (key.lower() + '.bin')
                assert path.read_bytes() == self.read(base, length), ('stale binary', path)

    def read(self, addr, n):
        assert ROM <= addr <= addr + n <= ROM + len(self.data), (hex(addr), n)
        return self.data[addr - ROM : addr - ROM + n]

    def unpack(self, addr, fmt):
        return struct.unpack('<' + fmt, self.read(addr, struct.calcsize('<' + fmt)))

    def pointer(self, addr):
        return self.unpack(addr, 'I')[0]

    def table(self, key, addr, count):
        base, width, limit = self.tables[key]
        assert (addr - base) % width == 0 and base <= addr <= addr + count * width <= base + limit * width, (
            key,
            hex(addr),
            count,
        )
        return self.read(addr, count * width)


class View:
    def __init__(self, image, name, header):
        self.name = name
        self.rom = image
        layout, self.edge_ptr, self.id, self.kind = image.unpack(header, 'I8xI2xH2xB')
        assert self.id and image.pointer(image.addr['gMapLayouts'] + 4 * (self.id - 1)) == layout, name
        self.w, self.h, border, cells, self.primary, secondary, frlg = image.unpack(layout, '6IB')
        assert not frlg, name
        self.stride = self.w + 15
        self.length = self.stride * (self.h + 14)
        self.cells = image.unpack(cells, f'{self.w*self.h}H')
        self.border = image.unpack(border, '4H')
        self.pal = {}
        self.metas = []
        self.busy = {0, 20, *range(1008, 1024)}
        self.busy_pal = set()
        for second, ptr in enumerate((self.primary, secondary)):
            pal, data, _, anim = image.unpack(ptr + 8, '4I')
            for i in (range(6, 13) if second else range(6)):
                self.pal[i] = image.unpack(pal + 32 * i, '16H')
            self.metas.append(data)
            self.busy.update(image.reserved[anim & ~1])
        if image.source:
            m = json.loads((image.source / 'data/maps' / name / 'map.json').read_text())
            desc = image.layouts[self.id - 1]
            assert (desc['id'], desc['width'], desc['height']) == (m['layout'], self.w, self.h), name
            for key, address in (('primary_tileset', self.primary), ('secondary_tileset', secondary)):
                assert image.addr[desc[key]] == address, (name, key)
            for key, address, length in (
                ('blockdata_filepath', cells, len(self.cells) * 2),
                ('border_filepath', border, 8),
            ):
                assert (image.source / desc[key]).read_bytes() == image.read(address, length), (name, key)
        self.chars = {}
        self.overrides = set()
        self.grid = (0,) * self.length
        self.links = []
        self.copies = {}

    def index(self, x, y):
        return (y + 7) * self.stride + x + 7

    def material(self, i):
        if i in self.copies:
            src, pos = self.copies[i]
            return src.cells[pos]
        x, y = i % self.stride - 7, i // self.stride - 7
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.cells[y * self.w + x]
        return self.border[(x & 1) + 2 * (y & 1)]

    def connect(self, world):
        if not self.edge_ptr:
            return
        n, ptr = self.rom.unpack(self.edge_ptr, '2I')
        for index in range(n):
            direction, offset, group, number = self.rom.unpack(ptr + 12 * index, 'B3xiBB')
            other = world[group, number]
            self.links.append(other)
            # Project receiver buffer positions into the neighbor's map.
            dx, dy = {1: (offset, self.h), 2: (offset, -other.h), 3: (-other.w, offset), 4: (self.w, offset)}[
                direction
            ]
            for i in range(self.length):
                x = i % self.stride - 7 - dx
                y = i // self.stride - 7 - dy
                if 0 <= x < other.w and 0 <= y < other.h:
                    pos = (other, y * other.w + x)
                    self.copies[i] = pos  # Last connection wins at a shared corner.

    def reserve(self, stats):
        # Count every native reference, even in cells with a custom drawing.
        ids = {v & 1023 for v in self.cells + self.border}
        for i, (src, pos) in self.copies.items():
            tile = src.cells[pos] & 1023
            bank = self.metas[tile >> 9]
            if 16 * (tile & 511) >= self.rom.size[bank]:
                # Never silently accept a missing native reference in view.
                x, y = i % self.stride - 7, i // self.stride - 7
                assert not any(
                    not self.cells[j * self.w + k] & 0xC00
                    for j in range(max(0, y - 5), min(self.h, y + 6))
                    for k in range(max(0, x - 7), min(self.w, x + 8))
                ), (self.name, src.name, x, y, hex(tile))
                stats['offscreen native holes'] += 1
            else:
                ids.add(tile)
        for tile in ids:
            bank, start = self.metas[tile >> 9], 16 * (tile & 511)
            assert start + 16 <= self.rom.size[bank], (self.name, hex(tile))
            for ref in self.rom.unpack(bank + start, '8H'):
                self.busy.add(ref & 1023)
                self.busy_pal.add(ref >> 12)

    def load(self, record, stats):
        rom = self.rom
        grid, ranges, palettes, w, h, nr, np = record
        assert (w, h) == (self.stride, self.h + 14), self.name
        self.grid = struct.unpack(f'<{w*h}H', rom.table('Grid', grid, w * h))
        for first, count, pointer in struct.iter_unpack('<HHI', rom.table('Ranges', ranges, nr)):
            assert count and first + count <= 1024, (self.name, first, count)
            data = rom.table('Tiles', pointer, count)
            for i in range(count):
                slot = first + i
                assert slot not in self.busy and slot not in self.chars, (self.name, 'char', slot)
                self.chars[slot] = data[32 * i : 32 * i + 32]
        assert nr + 2 <= 128 and len(self.chars) * 32 <= 8192, (self.name, 'DMA budget')
        for slot, pointer in struct.iter_unpack('<H2xI', rom.table('Palettes', palettes, np)):
            assert slot < 13 and slot not in self.busy_pal | self.overrides, (self.name, 'palette', slot)
            self.overrides.add(slot)
            self.pal[slot] = struct.unpack('<16H', rom.table('Colors', pointer, 1))
            assert self.pal[slot][0] == 0 and max(self.pal[slot]) < 32768, (self.name, slot)
        stats.update({'layouts': 1, 'chars': len(self.chars), 'palettes': np})
        for i, drawing in enumerate(self.grid):
            if not drawing:
                continue
            tile, _ = self.ink(drawing)
            assert tile == self.material(i) & 1023, (self.name, i, 'metatile guard', hex(tile))
            x, y = i % self.stride - 7, i // self.stride - 7
            if 0 <= x < self.w and 0 <= y < self.h:
                stats['authored drawings'] += 1
            elif i not in self.copies:
                stats['border drawings'] += 1

    @lru_cache(None)
    def ink(self, drawing):
        # Johto_GetTerrain returns four quadrants followed by an empty layer.
        base, stride, _ = self.rom.tables['Blocks']
        offset = base + (drawing - 1) * stride
        tile, *refs = struct.unpack('<9H', self.rom.table('Blocks', offset, 1))
        assert not any(refs[4:]), (self.name, drawing, 'nonempty overlay')
        pixels = []
        for ref in refs[:4]:
            char, pal = ref & 1023, ref >> 12
            assert char in self.chars and pal in self.pal, (self.name, drawing, char, pal)
            pixels.append(self.quadrant(ref))
        return tile, tuple(pixels)

    @lru_cache(None)
    def quadrant(self, ref):
        packed = self.chars[ref & 1023]
        palette = self.pal[ref >> 12]
        flip = (7 if ref & 1024 else 0) | (56 if ref & 2048 else 0)
        inks = []
        for pixel in range(64):
            i = pixel ^ flip
            color = (packed[i // 2] >> (4 * (i & 1))) & 15
            assert color, (self.name, 'unexpected transparent pixel', hex(ref))
            inks.append(palette[color])
        return struct.pack('<64H', *inks)

    def compare(self, stats):
        for i, (src, pos) in self.copies.items():
            x, y = pos % src.w, pos // src.w
            a, b = self.grid[i], src.grid[src.index(x, y)]
            if a or b:
                assert a and b and self.ink(a) == src.ink(b), (
                    'ink mismatch',
                    self.name,
                    src.name,
                    x,
                    y,
                    a,
                    b,
                )
                stats['identical custom copies'] += 1
        stats['copied cells'] += len(self.copies)
        stats['connections'] += len(self.links)


def verify(args):
    gba = args.rom or args.game / 'pokeemerald.gba'
    elf = args.elf or args.game / 'pokeemerald.elf'
    r = Image(gba, elf, None if args.linked_only else args.source)
    groups = json.loads((args.source / 'data/maps/map_groups.json').read_text())
    r.layouts = json.loads((args.source / 'data/layouts/layouts.json').read_text())['layouts']
    world = {}
    for group, key in enumerate(groups['group_order']):
        if not key.startswith('gMapGroup_Crossroads'):
            continue
        ptr = r.pointer(r.addr['gMapGroups'] + 4 * group)
        assert ptr == r.addr[key], key
        for number, name in enumerate(groups[key]):
            header = r.pointer(ptr + 4 * number)
            assert header == r.addr[name], (group, number, name)
            if r.read(header + 22, 1)[0] in (2, 3, 4):  # city, route or underground
                world[group, number] = View(r, name, header)
    base, width, count = r.tables['Layouts']
    records = {
        i: record
        for i, record in enumerate(struct.iter_unpack('<IIIHHBB2x', r.table('Layouts', base, count)))
        if any(record)
    }
    assert set(records) == {s.id for s in world.values()}, 'missing or unexpected terrain layouts'
    stats = Counter()
    for view in world.values():
        view.connect(world)
        view.reserve(stats)
        view.load(records[view.id], stats)
    for view in world.values():
        view.compare(stats)
        # Crossings retaining a primary bank only reload secondary VRAM.
        # Propagate surviving primary allocations along every such path.
        queue, seen = deque(view.links), {view}
        while queue:
            other = queue.popleft()
            if other in seen or other.primary != view.primary:
                continue
            seen.add(other)
            queue.extend(other.links)
            assert not any(c < 512 and c in other.busy for c in view.chars), (
                view.name,
                other.name,
                'inherited primary char',
            )
            assert not any(c < 6 and c in other.busy_pal for c in view.overrides), (
                view.name,
                other.name,
                'inherited primary palette',
            )
    print('ROM SHA256', hashlib.sha256(r.data).hexdigest())
    print('Linked terrain checks passed.', dict(stats))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable verification.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=Path.cwd())
    p.add_argument('--source', type=Path, default=Path.cwd())
    p.add_argument('--rom', type=Path)
    p.add_argument('--elf', type=Path)
    p.add_argument('--linked-only', action='store_true')
    verify(p.parse_args())
