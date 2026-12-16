#!/usr/bin/env python3
"""Walk through both shared-tileset gates and check the native framebuffer."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
from player_sprite_visibility import visible_pixels


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--route', choices=('route29', 'alph'), required=True)
    parser.add_argument('--expect-blank', action='store_true')
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rom = root / 'pokeemerald.gba'
    assert digest(rom) == args.rom_sha256
    original = digest(args.save)
    battery = out / 'input-copy.sav'
    assert battery != args.save.resolve()
    shutil.copyfile(args.save, battery)

    # Use the existing controller but select and verify the physical leaf
    # explicitly. The general tour switches on the Survey desk automatically.
    source = root / 'crossroads/tools/johto_network_smoke.py'
    sys.path.insert(0, str(source.parent))
    sys.argv = [str(source), '--save', str(battery), '--library', str(args.library),
                '--output', str(out / 'controller')]
    prefix, delimiter, _ = source.read_text().partition('plans=json.loads(')
    assert delimiter
    game = {'__name__': '__main__', '__file__': str(source)}
    exec(compile(prefix, str(source), 'exec'), game)
    game['dry_only'] = True
    walk, go, warp, current, pos, frames, key, close, lib, syms, read = (
        game[k] for k in ('walk', 'go', 'warp', 'current', 'pos', 'frames', 'key',
                          'close', 'lib', 'syms', 'read')
    )
    if args.route == 'route29':
        gate = 'JohtoRoute29_Route46Gate'
        sides = [('JohtoRoute29', (50,51), 6, 64, 0),
                 ('JohtoRoute46', (13,14), 33, 128, 1)]
        resident_stance, face = (3, 8), 32
    else:
        gate = 'JohtoRoute36_AlphGate'
        sides = [('JohtoRoute36', (78,79), 27, 128, 0),
                 ('RuinsOfAlph', (14,15), 6, 64, 1)]
        resident_stance, face = (3, 8), 64

    rows = []

    def facing():
        player = read(syms['gPlayerAvatar'] + 5, 1)
        return read(syms['gObjectEvents'] + player * 36 + 0x18, 1) & 15

    def save_and_continue():
        original_position = pos()
        starter = read(game['sb']() + 0x1590, 2)
        count = read(read('gPlayerPartyCountPtr'), 1)
        def party():
            start = read('gPlayerPartyPtr')
            return bytes(read(start + i, 1) for i in range(count * 100))
        team = party()
        key(8)
        frames(90)
        for _ in range(12):
            cursor = read('sStartMenuCursorPos', 1)
            if read(syms['sCurrentStartMenuActions'] + cursor, 1) == 5:
                break
            key(128)
        else:
            raise AssertionError('Save menu unavailable')
        key(1)
        for _ in range(8):
            frames(180)
            key(1)
        for _ in range(3):
            frames(120)
            key(2)
        assert read(syms['gMain'] + 4) == syms['CB2_Overworld'] | 1
        saved = out / 'gate-test.sav'
        assert lib.emu_save(str(saved).encode(), 0)
        assert lib.emu_init(str(rom).encode())
        assert lib.emu_save(str(saved).encode(), 1)
        frames(4500)
        key(8)
        frames(180)
        key(1)
        frames(300)
        assert read(syms['gMain'] + 4) == syms['CB2_Overworld'] | 1
        assert current() == gate and pos() == original_position
        assert read(read('gPlayerPartyCountPtr'), 1) == count and party() == team
        assert read(game['sb']() + 0x1590, 2) == starter
        game['write']('sWildEncountersDisabled', 1, 1)
        rows.append(dict(case='in-game-save-and-cold-continue', map=gate,
                         position=pos(), party_and_starter_preserved=True))

    def check_frame(label):
        path = out / (label + '.png')
        assert lib.emu_image(str(path).encode())
        with Image.open(path) as pixels:
            colors = len(pixels.convert('RGB').getcolors(240 * 160))
        visible, expected = visible_pixels(path, syms, read)
        rows.append(dict(case=label, map=current(), position=pos(), png=path.name,
                         facing=facing(), colors=colors, visible_player_pixels=visible, opaque_player_pixels=expected))
        if args.expect_blank:
            assert colors == 1 and visible == 0, rows[-1]
        else:
            assert colors > 10 and visible == expected, rows[-1]

    def crossing(approach, direction):
        walk(approach)
        region = current()
        x, y = approach
        threshold = (x, y + (-1 if direction == 64 else 1))
        # A direction-sensitive arrow first accepts a step onto its tile,
        # then a second press across the threshold. A door activates on entry.
        frames(16, direction)
        frames(180)
        if current() == region and pos() == threshold:
            frames(16, direction)
            frames(180)
        assert current() == gate, (approach, current(), pos())

    for region, leaves, y, direction, return_warp in sides:
        go(region)
        for x in leaves:
            crossing((x, y), direction)
            check_frame(f'{region}-{x}-arrival')
            warp(return_warp)
            assert current() == region
            arrival, orientation = pos(), facing()
            target = (leaves[0], y-1 if direction==128 else y+1)
            walk(target)
            assert pos() == target
            rows.append(dict(case=f'{region}-{x}-return-and-walk-away', map=region, arrival=arrival, facing=orientation, position=pos()))

    # Walk all the way across the room in each direction. Capture actual
    # controller frames through the visible passage with a stable sample rate.
    region, leaves, y, direction, _ = sides[0]
    go(region)
    crossing((leaves[0], y), direction)
    if not args.expect_blank:
        for y in (4, 11):
            for x, button in ((3, 32), (8, 16)):
                start = (x, y)
                walk(start)
                for _ in range(2):
                    frames(16, button)
                    frames(30)
                    assert current() == gate and pos() == start, (
                        "Joe walked through a gatehouse planter", gate, start, pos()
                    )
                check_frame(f"planter-{x}-{y}-collision")
    motion = out / 'motion'
    motion.mkdir(exist_ok=True)
    counter = 0
    def capture_frames(n=60, held=0):
        nonlocal counter
        while n:
            step = min(n, 4)
            frames(step, held)
            assert lib.emu_image(str(motion / f'{counter:04d}.png').encode())
            counter += 1
            n -= step
    game['frames'] = capture_frames
    walk(resident_stance)
    game['frames'] = frames
    check_frame('interior-aisle')
    save_and_continue()
    check_frame('after-cold-continue')
    frames(1, face)
    frames(30)
    key(1)
    frames(120)
    assert read('sLockFieldControls', 1)
    assert lib.emu_image(str(out / 'attendant.png').encode())
    close()
    warp(sides[1][4])
    assert current() == sides[1][0]
    crossing((sides[1][1][0], sides[1][2]), sides[1][3])
    warp(sides[0][4])
    assert current() == sides[0][0]
    rows.append(dict(case='through-passage-in-both-directions', map=current(), position=pos()))

    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '15', '-i',
                    str(motion / '%04d.png'), '-vf', 'scale=480:320:flags=neighbor',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    str(out / 'interior-walking.mp4')], check=True)
    assert digest(args.save) == original and digest(rom) == args.rom_sha256
    report = dict(rom_sha256=args.rom_sha256, copied_battery_sha256=original,
                  expected_blank=args.expect_blank, cases=rows,
                  test_conditions=['Native GBA controller input', 'Encounters suppressed in emulator RAM'])
    (out / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'PASS {gate} with {len(rows)} checks and {counter} captured frames')


if __name__ == '__main__':
    main()
