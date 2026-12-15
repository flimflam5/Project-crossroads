#!/usr/bin/env python3
"""Record genuine two-way overworld crossings and save on each route.

Use the same --game, --sha256, --library and --saves as johto_terrain_tour.py.
Choose a separate new --output directory. Requires ffmpeg for the clips.
"""

import argparse
import json
import multiprocessing
import os
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from johto_terrain_tour import HERE, stage, sha

# Start in town. Hold the indicated direction through the boundary until
# reaching the listed coordinate on the route. Repeat in reverse.
RIGHT, LEFT, UP, DOWN = 16, 32, 64, 128
REVERSE = {RIGHT: LEFT, LEFT: RIGHT, UP: DOWN, DOWN: UP}
FACING = {RIGHT: 4, LEFT: 3, UP: 2, DOWN: 1}
TRIPS = {
    'GoldenrodCity': [((30, 8), UP, 35, (14, 28)), ((30, 48), DOWN, 34, (14, 7))],
    'MahoganyTown': [((8, 22), LEFT, 42, (54, 14)), ((39, 22), RIGHT, 44, (9, 14))],
    'AzaleaTown': [((41, 23), RIGHT, 33, (7, 17))],
    'BlackthornCity': [((24, 36), DOWN, 45, (14, 9))],
    'NewBarkTown': [((7, 15), LEFT, 29, (86, 15))],
}


def hold(s, key, destination):
    """Keep a single button held. Log each position without stepping via debugger."""
    prev = s['current'](), s['pos']()
    path = []
    for _ in range(165):
        s['frames'](4, key)
        here = s['current'](), s['pos']()
        if prev != here:
            path.append(here)
        prev = here
        if here == destination:
            break
    s['frames'](40)
    assert (s['current'](), s['pos']()) == destination, (destination, path)
    assert s['facing']() == FACING[key]
    return path


def record(s, town, trip, dest):
    start, button, number, end = trip
    road = 'JohtoRoute' + str(number)
    name = f'{town}-Route{number}'
    home, away = (town, start), (road, end)
    s['walk'](start)
    s['frames'](70)
    history = [home]

    def trip_and_return():
        history.extend(hold(s, button, away))
        history.extend(hold(s, REVERSE[button], home))

    s['capture'](name, trip_and_return)
    assert history == history[::-1], ('Return did not retrace outbound path', history)
    # Separately re-enter the route, save through the normal menu there and
    # require the same return trip after powering the emulated machine back on.
    later = [home] + hold(s, button, away)
    s['save_continue'](name)
    later.extend(hold(s, REVERSE[button], home))
    assert later == history
    for extension in ('.mp4', '.png'):
        file = name + extension
        shutil.copyfile(s['out'] / file, dest / file)
    return dict(
        name=name,
        movement=history,
        save_continue=s['records'][-1],
        recording_sha256=sha(dest / (name + '.mp4')),
        continue_image_sha256=sha(dest / (name + '.png')),
    )


def run(job):
    args, town = job
    os.environ['TZ'] = f'UTC{time.gmtime().tm_hour - 12:+d}'
    time.tzset()
    old = args.saves / (town + '.sav')
    oldsha = sha(old)
    with TemporaryDirectory() as directory:
        private = Path(directory)
        load = stage(args.game, private)
        copy = private / 'input.sav'
        shutil.copyfile(old, copy)
        s = load(copy, args.library, private, args.sha256, local_start=True)
        assert s['current']() == town
        trips = [record(s, town, trip, args.output) for trip in TRIPS[town]]
        assert sha(old) == oldsha == sha(copy)
    return dict(town=town, original_battery_sha256=oldsha, original_unchanged=True, trips=trips)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=HERE.parents[1])
    p.add_argument('--sha256', required=True)
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--saves', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--jobs', type=int, default=2)
    args = p.parse_args()
    if not __debug__:
        p.error('Run with Python assertions enabled')
    args.game = args.game.resolve()
    assert sha(args.game / 'pokeemerald.gba') == args.sha256
    for town in TRIPS:
        assert (args.saves / (town + '.sav')).stat().st_size == 131072
    args.output.mkdir(parents=True)
    with multiprocessing.get_context('spawn').Pool(args.jobs, maxtasksperchild=1) as pool:
        rows = pool.map(run, [(args, town) for town in TRIPS], chunksize=1)
    assert sha(args.game / 'pokeemerald.gba') == args.sha256
    result = dict(
        rom_sha256=args.sha256,
        runs=rows,
        method=(
            'Automated controller input after Continue with old battery copies in libmGBA. '
            'Each 240 by 160 clip records a continuous D-pad round trip at 15 fps. '
            'Repeated separately with a normal menu Save on the route and cold Continue '
            'before the return walk. Only random encounters suppressed in test RAM.'
        ),
    )
    (args.output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
