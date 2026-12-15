#!/usr/bin/env python3
"""Cross the New Bark shore and both rebuilt Tohjo rooms through mGBA input."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    rom = root / 'pokeemerald.gba'
    original = args.save.read_bytes()
    assert hashlib.sha256(rom.read_bytes()).hexdigest() == args.rom_sha256
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    walker = root / 'crossroads/tools/johto_network_smoke.py'
    with tempfile.TemporaryDirectory(prefix='black-ledger-tohjo-') as directory:
        temp = Path(directory)
        battery = temp / 'old-copy.sav'
        shutil.copyfile(args.save, battery)
        sys.argv = [walker.name, '--save', str(battery), '--library', str(args.library.resolve()),
                    '--output', str(temp / 'controller')]
        game = {'__name__': '__main__', '__file__': str(walker)}
        exec(compile(walker.read_text().split('plans=json.loads(')[0], str(walker), 'exec'), game)
        read, go, walk, warp, frames, key, current, positions, close, lib = (
            game[n] for n in ('read', 'go', 'walk', 'warp', 'frames', 'key', 'current', 'pos', 'close', 'lib'))

        def snapshot(name):
            assert lib.emu_image(str(output / (name + '.png')).encode())

        go('NewBarkTown')
        walk((45, 21)); frames(1, 64); frames(20); key(1); frames(180); close()
        assert read('sJohtoTestAccess', 1) == 1
        snapshot('New-Bark-to-Tohjo-approach')
        exits = game['maps']['NewBarkTown']['warp_events']
        warp(next(i for i, e in enumerate(exits) if e['dest_map'] == 'MAP_TOHJO_FALLS_1_F'))
        assert current() == 'TohjoFalls_1F' and positions() == (10, 19)
        game['dry_only'] = True
        walk((20, 11))
        snapshot('Tohjo-Falls-lower-gallery')
        walk((20, 8)); frames(16, 32); frames(30)
        assert positions() == (19, 8)
        frames(16, 32); frames(30)
        assert positions() == (19, 8), 'Cliff tile pass-through'
        warp(0)
        assert current() == 'TohjoFalls_2F' and positions() == (5, 16)
        walk((23, 6)); frames(1, 64); frames(20); key(1); frames(120)
        assert read('sLockFieldControls', 1)
        snapshot('Tohjo-Falls-upper-boundary-sign'); close()
        walk((18, 14))
        snapshot('Tohjo-Falls-upper-pool')
        warp(0)
        assert current() == 'TohjoFalls_1F' and positions() == (22, 4)
        game['dry_only'] = False
        walk((11, 11))
        assert read('gPlayerAvatar', 1) & 8
        snapshot('Joe-surfing-below-Tohjo-Falls')
        walk((7, 12))
        assert not read('gPlayerAvatar', 1) & 8
        warp(1)
        assert current() == 'NewBarkTown'
        walk((43, 19)); snapshot('Tohjo-return-to-New-Bark')
        assert args.save.read_bytes() == original
        data = dict(rom_sha256=args.rom_sha256, save_sha256=hashlib.sha256(original).hexdigest(),
                    cases=['New Bark cave mouth return', 'lower and upper rungs', 'lower cliff bump',
                           'upper regional boundary notice', 'Joe Surf and dismount'],
                    warp_trials=game['warp_trials'])
        (output / 'coverage.json').write_text(json.dumps(data, indent=2) + '\n')
        print('Tohjo shore, both rooms, cave mouth and ladder back, collision, sign, Surf and dismount passed.')


if __name__ == '__main__':
    main()
