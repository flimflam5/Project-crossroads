#!/usr/bin/env python3
"""Check the rebuilt Gym training floors with native mGBA controller input."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

from johto_gym_training_rooms import ROOMS


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--gym', choices=tuple(ROOMS), required=True)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rom = root / 'pokeemerald.gba'
    original_save = digest(args.save)
    assert digest(rom) == args.rom_sha256
    driver = root / 'crossroads/tools/johto_network_smoke.py'
    code, marker, _ = driver.read_text().partition('plans=json.loads(')
    assert marker

    with tempfile.TemporaryDirectory(prefix='black-ledger-gym-') as directory:
        private = Path(directory)
        battery = private / 'fixture-copy.sav'
        shutil.copyfile(args.save, battery)
        sys.argv = [str(driver), '--save', str(battery), '--library', str(args.library.resolve()),
                    '--output', str(private / 'driver')]
        sys.path.insert(0, str(driver.parent))
        state = {'__name__': '__main__', '__file__': str(driver)}
        exec(compile(code, str(driver), 'exec'), state)
        state['dry_only'] = True
        current, walk, warp, go, frames, pos, read, key, close, lib = (
            state[name] for name in ('current', 'walk', 'warp', 'go', 'frames', 'pos', 'read', 'key', 'close', 'lib')
        )
        def failed(kind, error, trace):
            lib.emu_image(str(out / 'failure.png').encode())
            sys.__excepthook__(kind, error, trace)

        sys.excepthook = failed
        city = args.gym.removesuffix('_Gym')
        results = dict(rom_sha256=args.rom_sha256, fixture_sha256=original_save, gym=args.gym,
                       initial_map=current(), initial_position=pos(), doors=[])
        exits = [e for e in state['maps'][args.gym]['warp_events'] if e['dest_map']==state['maps'][city]['id']]
        assert len(exits)==2
        events = state['maps'][city]['warp_events']
        movie_frame = 0

        def screen(label):
            path = out / f'{label}.png'
            assert lib.emu_image(str(path).encode())
            return path

        def capture(ticks, button=0):
            nonlocal movie_frame
            for _ in range(ticks):
                frames(4, button)
                if args.record:
                    path = private / f'frame-{movie_frame:04}.png'
                    assert lib.emu_image(str(path).encode())
                    movie_frame += 1

        go(city)
        for leaf, exit_event in enumerate(exits):
            exterior_index = int(exit_event['dest_warp_id'])
            exterior = events[exterior_index]
            x, y = exterior['x'], exterior['y']
            walk((x + (-1 if leaf else 1), y + 1))
            walk((x, y + 1))
            assert warp(exterior_index)[1] == args.gym
            assert pos() == (exit_event['x'], exit_event['y']), (city, leaf, pos())
            screen(f'leaf-{leaf}-arrive')
            if leaf == 0:
                capture(12)
                for step in range(4):
                    capture(4, 64)
                    capture(4)
                    assert pos() == (6, 18 - step), (city, pos())
                capture(15)
                walk((8, 11))
                court_image = screen('lit-court')
                with Image.open(court_image) as image:
                    colors = image.convert('RGB').getcolors(65536)
                    assert max((count for count, color in colors if max(color) < 24), default=0) < 6000
                walk((3, 9))
                frames(16, 32)
                frames(70)
                assert pos() == (3, 9), (city, 'Walked into practice fixture', pos())
                walk((3, 5))
                frames(1, 64)
                frames(20)
                key(1)
                frames(130)
                assert read('sLockFieldControls', 1), 'Guide does not answer'
                screen('guide')
                close()
                walk((15, 3))
                frames(1, 64)
                frames(20)
                key(1)
                frames(130)
                assert read('sLockFieldControls', 1), 'Notice does not open'
                screen('notice')
                close()
            else:
                walk((exit_event['x'], exit_event['y'] - 2))
            assert warp(leaf)[1] == city
            assert pos() == (x, y + 1), (city, leaf, pos(), (x, y + 1))
            screen(f'leaf-{leaf}-return')
            walk((x, y + 2))
            results['doors'].append(dict(leaf=leaf, interior_arrival=[exit_event['x'], exit_event['y']],
                                        exterior_arrival=[x, y + 1], after_walking=[x, y + 2]))

        results.update(result='PASS', guide=True, notice=True, equipment_collision=True)
        assert digest(rom) == args.rom_sha256 and digest(args.save) == original_save
        if args.record:
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', '15',
                            '-i', str(private / 'frame-%04d.png'), '-vf', 'scale=480:320:flags=neighbor',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / 'movement.mp4')],
                           check=True)
        (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
        print(args.gym, 'native doors, walk-away, guide, notice, fixture and lit court PASS', flush=True)


if __name__ == '__main__':
    main()
