#!/usr/bin/env python3
"""Exercise Goldenrod doors, landings and old-save recovery using mGBA controls."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from build_johto_goldenrod import CITY, OWNED


def exercise_light_puzzle(game, capture):
    read, frames, key, syms = (game[n] for n in ('read', 'frames', 'key', 'syms'))
    yes_no_task = syms['Task_HandleYesNoInput'] | 1

    def wait_for_yes_no():
        for _ in range(24):
            if any(read(syms['gTasks']+40*i+4, 1) and read(syms['gTasks']+40*i) == yes_no_task
                   for i in range(16)):
                frames(15)
                return
            frames(30)
        raise AssertionError('The light board never displayed its Yes/No choices')

    def check_message(label):
        frames(150)
        actual = bytes(read(syms['gStringVar4']+i, 1) for i in range(12))
        expected = bytes(read(syms[label]+i, 1) for i in range(12))
        assert actual == expected, ('Unexpected light-board result', label)
        game['close']()

    game['go']('GoldenrodGameCorner')
    game['walk']((10, 7))
    frames(1, 64); frames(20)
    assert game['pos']() == (10, 7)
    key(1); wait_for_yes_no(); capture('Goldenrod-lights-puzzle')
    key(2); check_message('GoldenrodLightsReset')
    key(1); wait_for_yes_no(); key(1); wait_for_yes_no()
    key(2); check_message('GoldenrodLightsSolved')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    rom = root / 'pokeemerald.gba'
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    digest = lambda filename: hashlib.sha256(filename.read_bytes()).hexdigest()
    assert digest(rom) == args.rom_sha256
    old_digest = digest(args.save)
    walker = root / 'crossroads/tools/johto_network_smoke.py'
    setup, marker, _ = walker.read_text().partition('plans=json.loads(')
    assert marker
    with tempfile.TemporaryDirectory(prefix='black-ledger-goldenrod-') as directory:
        private = Path(directory)
        battery = private / 'old-copy.sav'
        shutil.copyfile(args.save, battery)
        sys.argv = [walker.name, '--save', str(battery), '--library', str(args.library.resolve()),
                    '--output', str(private / 'control')]
        game = {'__name__': '__main__', '__file__': str(walker)}
        exec(compile(setup, str(walker), 'exec'), game)
        sys.excepthook = sys.__excepthook__
        game['dry_only'] = True
        maps, positions, current, path, walk, warp, go, lib, read, frames, key = (
            game[n] for n in ('maps', 'pos', 'current', 'path', 'walk', 'warp', 'go', 'lib', 'read', 'frames', 'key'))
        assert current() == CITY and positions() != (35, 8) and game['safe'](CITY, positions())
        print('Old station-floor position relocated on Continue:', positions(), flush=True)
        rows = []
        from build_johto_exchange import OWNED as CANAL
        toured = set(OWNED) | set(CANAL)
        toured |= {CITY + '_Gym', CITY + '_Mart'}
        movie = private / 'frames'
        movie.mkdir()
        sequence = 0

        def image(name):
            assert lib.emu_image(str(output / (name + '.png')).encode())

        def away():
            x, y = positions()
            blocked = game['active_warps'](current())
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                target = (x + dx, y + dy)
                if target not in blocked and path(current(), target) == [target]:
                    walk(target)
                    return target
            raise AssertionError(('No walk-away from arrival', current(), positions()))

        def facing():
            return read(game['syms']['gObjectEvents'] + read(game['syms']['gPlayerAvatar'] + 5, 1)*36 + 24, 1) & 15

        def capture(seconds, control=0):
            nonlocal sequence
            for _ in range(seconds):
                frames(4, control)
                assert lib.emu_image(str(movie / f'{sequence:05}.png').encode())
                sequence += 1

        image('Goldenrod-old-save-continue')
        for name in sorted(toured, key=lambda n: (n != CITY, n)):
            go(name)
            sample = (game['size'][name][0] // 2, game['size'][name][1] // 2)
            if sample not in game['active_warps'](name) and path(name, sample) is not None:
                walk(sample)
            image(name)
            doorway_start = private / 'doorway-start.snapshot'
            assert lib.emu_state(str(doorway_start).encode(), 0)
            for ordinal, event in enumerate(maps[name]['warp_events']):
                if (name, ordinal) in game['arrival_only']:
                    continue
                assert lib.emu_state(str(doorway_start).encode(), 1)
                src, arrival = warp(ordinal)
                at = positions()
                destination = maps[arrival]['warp_events'][int(event['dest_warp_id'])]
                assert abs(at[0] - destination['x']) + abs(at[1] - destination['y']) <= 1, (name, ordinal, at, destination)
                assert facing() in (1, 2, 3, 4), (name, ordinal, at, facing())
                rows.append(dict(source=src, door=ordinal, destination=arrival,
                                 arrival=at, facing=facing(), walk_away=away()))
                print('Native threshold:', name, ordinal, 'to', arrival, at, flush=True)
            assert lib.emu_state(str(doorway_start).encode(), 1)
            print('All departure segments, arrival and walk-away:', name, flush=True)

        go(CITY)
        x, y = (35, 8)
        walk((x, y+2))
        image('Goldenrod-station-exterior')
        capture(8); capture(4, 64); capture(5); capture(4, 64); capture(42)
        assert current() == 'GoldenrodRailStation'
        image('Goldenrod-station-through-door')
        capture(4, 64); capture(5)
        assert current() == 'GoldenrodRailStation'
        # Prove service menus and their return through actual player interaction.
        for name, position, blocked in (
            ('GoldenrodDepartmentStore_2F', (8, 8), (8, 7)),
            ('GoldenrodDepartmentStore_3F', (10, 8), (10, 7)),
            ('GoldenrodDepartmentStore_4F', (9, 10), (9, 9)),
        ):
            go(name)
            walk(position)
            frames(1, 64); frames(20)
            assert positions() == position and blocked not in game['active_warps'](name)
            for _ in range(6):
                key(1); frames(180)
                if read(game['syms']['gMain'] + 4) == game['syms']['CB2_BuyMenu'] | 1:
                    break
            else:
                raise AssertionError((name, 'Native Buy menu did not open', positions(), facing()))
            image(name + '-counter')
            for _ in range(6):
                key(2); frames(95)
            assert current() == name and not read('sLockFieldControls', 1)
        exercise_light_puzzle(game, image)
        go('GoldenrodRailStation')
        saved_position = away()
        key(8); frames(90)
        for _ in range(12):
            selection = read('sStartMenuCursorPos', 1)
            if read(game['syms']['sCurrentStartMenuActions'] + selection, 1) == 5:
                break
            key(128)
        else:
            raise AssertionError('Save menu action missing')
        key(1); frames(180)
        for _ in range(8):
            key(1); frames(180)
        assert lib.emu_save(str(battery).encode(), 0)
        assert lib.emu_init(str(rom).encode()) and lib.emu_save(str(battery).encode(), 1)
        frames(4500); key(8); frames(180); key(1); frames(300)
        assert current() == 'GoldenrodRailStation' and positions() == saved_position
        assert digest(args.save) == old_digest and digest(rom) == args.rom_sha256
        image('Goldenrod-station-saved-continue')
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-framerate', '15',
                        '-i', str(movie / '%05d.png'), '-vf', 'scale=720:480:flags=neighbor',
                        '-pix_fmt', 'yuv420p', str(output / 'Goldenrod-station-movement.mp4')], check=True)
        (output / 'coverage.json').write_text(json.dumps(dict(rom_sha256=args.rom_sha256,
            old_save_sha256=old_digest, toured=sorted(toured), door_trials=rows,
            native_services=['department counters 2F, 3F, 4F', 'three-light puzzle'],
            native_save_continue=True), indent=2) + '\n')
        print(f'{len(rows)} door and stair segments, native services and Save/Continue passed.', flush=True)


if __name__ == '__main__':
    main()
