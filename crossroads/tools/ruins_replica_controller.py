#!/usr/bin/env python3
"""Exercise both Ruins ladders and every native replica interaction with mGBA controls."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
ENTRANCE = 'RuinsOfAlph_HallEntrance'
HALL = 'RuinsOfAlph_UndergroundHall'
TO_RUINS = ('JohtoRoute39', 'JohtoRoute38', 'EcruteakCity', 'JohtoRoute37',
            'JohtoRoute36', 'RuinsOfAlph', ENTRANCE)
EXPECTED_MESSAGE = 'A replica of an ancient POKéMON.'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True, help='A battery save with an Olivine starter')
    parser.add_argument('--output', type=Path, required=True, help='A new private QA directory')
    parser.add_argument('--library', type=Path, default=Path('/tmp/johto-bridge.so'))
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--elf-sha256', required=True)
    parser.add_argument('--record', action='store_true', help='Encode the first foyer-to-hall journey using ffmpeg')
    args = parser.parse_args()
    rom = ROOT / 'pokeemerald.gba'
    elf = ROOT / 'pokeemerald.elf'
    assert sha256(rom) == args.rom_sha256 and sha256(elf) == args.elf_sha256
    original_hash = sha256(args.save)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    private = output / 'private'
    private.mkdir()
    copied = private / 'input-copy.sav'
    shutil.copyfile(args.save, copied)

    # This suite starts through the real title menu, visits the Survey desk, and
    # disables random battles in scratch RAM. Map, script and position data are
    # read-only. Keep the walker's own snapshots out of the public evidence.
    walker = ROOT / 'crossroads/tools/johto_network_smoke.py'
    sys.argv = [str(walker), '--save', str(copied), '--output', str(private / 'network'),
                '--library', str(args.library.resolve()), '--targets', '']
    runner = runpy.run_path(str(walker))
    game = runner['frames'].__globals__
    read, current, frames = game['read'], game['current'], game['frames']
    glyphs = {ch: int(value, 16) for ch, value in re.findall(
        r"^'(.)'\s*= ([A-F0-9]{2})\b", (ROOT / 'charmap.txt').read_text(), re.M)}
    expected = bytes(glyphs[ch] for ch in EXPECTED_MESSAGE) + b'\xff'
    results = []

    def capture(path):
        assert game['lib'].emu_image(str(path).encode())

    def inspect(room):
        markers = game['maps'][room]['bg_events']
        for index, marker in enumerate(markers):
            x, y = marker['x'], marker['y']
            for dx, dy, button in ((0, 1, 64), (1, 0, 32), (-1, 0, 16), (0, -1, 128)):
                stance = (x + dx, y + dy)
                if stance not in game['active_warps'](room) and game['path'](room, stance) is not None:
                    break
            else:
                raise AssertionError(('No reachable statue', room, index))
            game['walk'](stance)
            frames(1, button)
            frames(20)
            assert game['pos']() == stance and not read('sLockFieldControls', 1)
            game['key'](1)
            frames(80)
            assert read('sLockFieldControls', 1), ('Silent statue', room, index)
            printed = bytes(read(game['syms']['gStringVar4'] + j, 1) for j in range(len(expected)))
            assert printed == expected, ('Unexpected dialogue', room, index, printed)
            if index in (0, len(markers) - 1):
                frames(180)
                capture(output / f'{room}-message-{index}.png')
            game['close']()
            assert current() == room
            results.append(dict(map=room, replica=[x, y], approach=stance, dialogue=EXPECTED_MESSAGE))
            print('Replica', room, index + 1, '/', len(markers), flush=True)

    frame_number = 0
    next_capture = 1
    frame_path = private / 'frames'

    def capture_frames(count=60, buttons=0):
        nonlocal frame_number, next_capture
        while count:
            chunk = min(count, next_capture)
            frames(chunk, buttons)
            count -= chunk
            next_capture -= chunk
            if next_capture == 0:
                capture(frame_path / f'{frame_number:05}.png')
                frame_number += 1
                next_capture = 6

    for stop in TO_RUINS:
        game['go'](stop)
        assert current() == stop
    capture(output / 'entrance.png')
    inspect(ENTRANCE)
    for leaf in (1, 2):
        if leaf == 1 and args.record:
            frame_path.mkdir()
            game['frames'] = capture_frames
        game['warp'](leaf)
        game['frames'] = frames
        assert current() == HALL
        if leaf == 1:
            capture(output / 'hall.png')
            inspect(HALL)
        game['warp'](leaf - 1)
        assert current() == ENTRANCE
    game['warp'](0)
    assert current() == 'RuinsOfAlph'
    assert len(results) == 38
    assert sha256(args.save) == original_hash
    assert sha256(rom) == args.rom_sha256 and sha256(elf) == args.elf_sha256
    if args.record:
        assert frame_number >= 15
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-framerate', '10', '-i', str(frame_path / '%05d.png'),
                        '-vf', 'scale=480:320:flags=neighbor', '-c:v', 'libx264', '-crf', '15',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output / 'foyer-to-hall.mp4')], check=True)
    report = dict(rom_sha256=args.rom_sha256, elf_sha256=args.elf_sha256, save_sha256=original_hash,
                  travel=game['transitions'], warps=game['warp_trials'], replicas=results, result='PASS')
    (output / 'coverage.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
