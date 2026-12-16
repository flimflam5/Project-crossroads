#!/usr/bin/env python3
"""Load genuine old Safari-coast batteries on the exact candidate and walk away."""

import argparse
import ctypes
import hashlib
import json
import shutil
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES = (
    ('legacy-wall', 'JohtoRoute47', (10, 7), False),
    ('legacy-water', 'JohtoRoute48', (7, 13), False),
    ('legacy-furniture', 'SafariReception', (3, 6), False),
    ('legacy-surf-to-dry', 'SafariWetlands', (31, 14), True),
)
DIRS = ((0, -1, 64), (0, 1, 128), (-1, 0, 32), (1, 0, 16))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def symbols(elf):
    result = {}
    for line in subprocess.check_output(['arm-none-eabi-nm', '-an', str(elf)], text=True).splitlines():
        tokens = line.split()
        if len(tokens) == 3:
            try:
                result[tokens[2]] = int(tokens[0], 16)
            except ValueError:
                pass
    return result


class Core:
    def __init__(self, library):
        self.lib = ctypes.CDLL(str(library))
        self.lib.emu_init.argtypes = [ctypes.c_char_p]
        self.lib.emu_save.argtypes = [ctypes.c_char_p, ctypes.c_int]
        self.lib.emu_read.argtypes = [ctypes.c_uint, ctypes.c_int]
        self.lib.emu_read.restype = ctypes.c_uint
        self.lib.emu_frames.argtypes = [ctypes.c_int, ctypes.c_int]
        self.lib.emu_image.argtypes = [ctypes.c_char_p]

    def read(self, where, width=4):
        return self.lib.emu_read(self.syms.get(where, where), width)

    def bytes(self, where, count):
        return bytes(self.read(where + i, 1) for i in range(count))

    def frames(self, count, key=0):
        self.lib.emu_frames(key, count)

    def start(self, rom, battery, table):
        self.syms = table
        assert self.lib.emu_init(str(rom).encode())
        assert self.lib.emu_save(str(battery).encode(), 1)
        self.frames(4500)
        assert self.read(self.syms['gMain'] + 4) == self.syms['CB2_BlackLedgerTitle'] | 1
        self.frames(1, 8)
        self.frames(180)
        self.frames(1, 1)
        self.frames(300)
        assert self.read(self.syms['gMain'] + 4) == self.syms['CB2_Overworld'] | 1
        assert self.read('sJohtoTestAccess', 1) == 0

    def pos(self):
        sb = self.read('gSaveBlock1Ptr')
        return self.read(sb, 2), self.read(sb + 2, 2)

    def map_id(self):
        sb = self.read('gSaveBlock1Ptr')
        return self.read(sb + 4, 1), self.read(sb + 5, 1)

    def surfing(self):
        return bool(self.read('gPlayerAvatar', 1) & 8)

    def contents(self):
        sb = self.read('gSaveBlock1Ptr')
        key = self.read(self.read('gSaveBlock2Ptr') + 0xAC)
        return (
            self.bytes(self.read('gPlayerPartyPtr'), self.read(self.read('gPlayerPartyCountPtr'), 1) * 100),
            self.bytes(self.read('gPokemonStoragePtr'), 0x83D0),
            self.bytes(sb + 0x1270, 300),
            self.read(sb + 0x1590, 2),
            self.read(sb + 0x490) ^ key,
            self.bytes(sb + 0x498, 0xC8),
            tuple((self.read(sb + 0x560 + i * 4, 2), self.read(sb + 0x562 + i * 4, 2) ^ (key & 0xFFFF))
                  for i in range(186)),
        )

    def image(self, path):
        assert self.lib.emu_image(str(path).encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old-rom', type=Path, required=True)
    parser.add_argument('--old-elf', type=Path, required=True)
    parser.add_argument('--save-directory', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    opts = parser.parse_args()
    out = opts.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    candidate = ROOT / 'pokeemerald.gba'
    assert digest(candidate) == opts.rom_sha256
    old_symbols, new_symbols = symbols(opts.old_elf), symbols(ROOT / 'pokeemerald.elf')
    core = Core(opts.library.resolve())
    layouts = {x['id']: x for x in json.loads((ROOT / 'data/layouts/layouts.json').read_bytes())['layouts']}
    results = []
    for label, name, expected, surfing in CASES:
        source = opts.save_directory / f'{label}.sav'
        baseline_digest = digest(source)
        battery = out / f'{label}-copy.sav'
        shutil.copyfile(source, battery)
        core.start(opts.old_rom.resolve(), battery, old_symbols)
        assert core.pos() == expected and core.surfing() == surfing, (label, core.pos(), expected)
        old_map, inventory = core.map_id(), core.contents()
        core.image(out / f'{label}-old.png')
        core.start(candidate, battery, new_symbols)
        arrival = core.pos()
        assert core.map_id() == old_map and core.contents() == inventory
        assert not core.surfing(), (label, arrival)
        assert surfing or arrival != expected, (label, arrival)
        record = json.loads((ROOT / f'data/maps/{name}/map.json').read_bytes())
        layout = layouts[record['layout']]
        w, h = layout['width'], layout['height']
        blocks = (ROOT / layout['blockdata_filepath']).read_bytes()
        tiles = struct.unpack(f'<{w * h}H', blocks)
        blocked = {(e['x'], e['y']) for e in record['object_events'] + record['warp_events']}
        def dry(x, y):
            return (0 <= x < w and 0 <= y < h and (x, y) not in blocked
                    and not tiles[y * w + x] & 0x0C00 and tiles[y * w + x] >> 12 == 3)
        assert dry(*arrival), (label, arrival)
        core.image(out / f'{label}-recovered.png')
        x, y = arrival
        dx, dy, key = next((dx, dy, key) for dx, dy, key in DIRS if dry(x + dx, y + dy))
        core.frames(16, key)
        core.frames(90)
        assert core.map_id() == old_map and core.pos() == (x + dx, y + dy)
        assert digest(source) == baseline_digest and digest(battery) == baseline_digest
        results.append(dict(fixture=label, map=name, old=expected, old_surfing=surfing,
                            arrival=arrival, walked_to=core.pos(), original_save_sha256=baseline_digest,
                            party_boxes_bag_money_flags_preserved=True))
        print(label, name, expected, '→', arrival, '→', core.pos(), flush=True)
    (out / 'legacy-results.json').write_text(json.dumps(
        dict(old_rom_sha256=digest(opts.old_rom), candidate_rom_sha256=digest(candidate), cases=results),
        indent=2,
    ) + '\n')


if __name__ == '__main__':
    main()
