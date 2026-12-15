#!/usr/bin/env python3
"""Controller visits to the underground signs and galleries, in libmGBA.

Run next to johto_terrain_tour.py. Pass the same --game, --library, --saves,
--sha256 and a new --output directory. Each tour starts from a separate
private battery copy and walks back to the origin or another named exterior.
The driver suppresses random encounters in emulator RAM. Water access on
the islands is obtained at the Olivine survey desk with normal inputs.
Requires ffmpeg for the four recorded sign approaches. Add --hall-sweep to
try every wall contact in both Alph halls. For the old ROM use --baseline
instead, which records the same contacts but permits obstructed sprites.
"""

import argparse
import hashlib
import json
import multiprocessing
import os
import shutil
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from johto_terrain_tour import stage, enable_survey, sha, shot


def floors(place, n):
    return [f'{place}_{i}F' for i in range(1, n + 1)]


TOURS = {
    'well': ('AzaleaTown', floors('SlowpokeWell', 2), 'AzaleaTown'),
    'alph': ('VioletCity', floors('AlphChambers', 3), 'RuinsOfAlph'),
    'mortar': ('EcruteakCity', floors('MtMortar', 4), 'JohtoRoute42'),
    'whirl': ('OlivineCity', floors('WhirlIslands', 4), 'JohtoRoute41'),
    'dark': ('VioletCity', floors('DarkCave', 3), 'JohtoRoute45'),
    'ice': ('MahoganyTown', floors('IcePath', 4), 'BlackthornCity'),
    'falls': ('NewBarkTown', floors('TohjoFalls', 2), 'NewBarkTown'),
    'cliff': ('CianwoodCity', floors('CliffCave', 3), 'JohtoRoute47'),
    'tower': ('CianwoodCity', floors('LedgerEmbeddedTower', 3), 'JohtoRoute47'),
    'hall': ('VioletCity', ['RuinsOfAlph_HallEntrance', 'RuinsOfAlph_UndergroundHall'], 'RuinsOfAlph'),
}

# (coordinate relative to the sign, held button, expected engine facing)
SIDES = {'south': (0, 1, 64, 2), 'west': (-1, 0, 16, 4), 'east': (1, 0, 32, 3), 'north': (0, -1, 128, 1)}
SIGN_TOURS = {'well', 'alph', 'mortar', 'whirl'}


class Capture:
    """Sample every fourth native frame without changing button durations."""

    def __init__(self, session):
        self.s = session
        self.temp = session['out'] / 'capture.png'
        self.process = None
        self.frames = 0

    def begin(self, path):
        self.frames = 0
        self.process = subprocess.Popen(
            [
                'ffmpeg',
                '-loglevel',
                'error',
                '-framerate',
                '15',
                '-f',
                'image2pipe',
                '-vcodec',
                'png',
                '-i',
                '-',
                '-threads',
                '1',
                '-pix_fmt',
                'yuv420p',
                '-movflags',
                '+faststart',
                str(path),
            ],
            stdin=subprocess.PIPE,
        )

    def step(self, frames, n, k):
        if not self.process:
            frames(n, k)
            return
        while n:
            count = min(n, 4 - (self.frames % 4))
            frames(count, k)
            n -= count
            self.frames += count
            if self.frames % 4 == 0:
                assert self.s['lib'].emu_image(os.fsencode(self.temp))
                self.process.stdin.write(self.temp.read_bytes())

    def finish(self):
        if self.process:
            self.process.stdin.close()
            assert self.process.wait() == 0
            self.process = None


def signs(s, out, tour, views, capture):
    g, read = s['g'], s['read']
    n = s['current']()
    [event] = g['maps'][n]['bg_events']
    assert event['type'] == 'sign' and event['player_facing_dir'] == 'BG_EVENT_PLAYER_FACING_ANY'
    x, y = event['x'], event['y']
    script = event['script']
    target = s['syms'][script + '_Text']
    message = bytearray()
    for i in range(400):
        message.append(read(target + i, 1))
        if message[-1] == 255:
            break
    assert 8 < len(message) < 400 and message[-1] == 255
    log = []
    for side, (dx, dy, k, face) in SIDES.items():
        start = (x + dx, y + dy)
        if not g['safe'](n, start):
            continue
        assert g['path'](n, start) is not None, (n, side)
        label = f'{n}-{side}'
        recording = out / (label + '.mp4')
        if capture and not log:
            capture.begin(recording)
        s['walk'](start)
        g['frames'](36, k)
        g['frames'](25)
        assert (s['current'](), s['pos'](), s['facing']()) == (n, start, face), (n, side)
        views.append(shot(s, label + '-approach', out))
        assert not read('sLockFieldControls', 1)
        s['key'](1)
        g['frames'](220)
        assert read('sLockFieldControls', 1) and s['pos']() == start and s['facing']() == face
        actual = bytes(read(s['syms']['gStringVar4'] + i, 1) for i in range(len(message)))
        assert message == actual, (n, script, actual, message)
        views.append(shot(s, label + '-dialogue', out))
        s['close']()
        assert s['pos']() == start and not read('sLockFieldControls', 1)
        candidates = [(start[0] + u, start[1] + v) for u, v, _, _ in SIDES.values()]
        away = next(p for p in candidates if g['safe'](n, p) and p not in g['active_warps'](n))
        s['walk'](away)
        assert s['pos']() == away and s['current']() == n
        log.append(
            dict(
                map=n,
                side=side,
                script=script,
                at=[x, y],
                position=start,
                facing=face,
                blocked=True,
                rom_text_matches_buffer=True,
                walked_away=away,
                text_sha256=hashlib.sha256(message).hexdigest(),
            )
        )
        if capture and len(log) == 1:
            capture.finish()
            log[-1].update(
                recording=recording.name, recording_sha256=sha(recording), frames=capture.frames // 4, fps=15
            )
    assert len(log) == {'well': 4, 'alph': 3, 'mortar': 1, 'whirl': 1}[tour], (n, log)
    return log


def scenic_walk(s):
    """Choose a reachable, varied stretch of the current underground room."""
    n, g = s['current'](), s['g']
    w, h = g['size'][n]

    def value(x, y):
        return g['raw'][n][y * w + x] if 0 <= x < w and 0 <= y < h else 0

    def score(p):
        x, y = p
        blocks = [value(i, j) for i in range(x - 7, x + 8) for j in range(y - 4, y + 6)]
        floor = sum(v >> 12 == 3 for v in blocks)
        water = sum(v >> 12 == 1 for v in blocks)
        return min(floor, 97) + 4 * min(water, 20) + 5 * len(set(blocks)) + 20 * min(blocks.count(0x3214), 6)

    options = [
        (x, y)
        for y in range(h)
        for x in range(w)
        if g['safe'](n, (x, y)) and (x, y) not in g['active_warps'](n)
    ]
    for p in sorted(options, key=score, reverse=True):
        if g['path'](n, p):
            s['walk'](p)
            assert s['pos']() == p and s['current']() == n
            return
    raise AssertionError(('No reachable scene', n))


def sweep(s, out):
    """Approach each repaired lintel from the floor below and face north."""
    from player_sprite_visibility import visible_pixels

    g, n = s['g'], s['current']()
    w, h = g['size'][n]
    cells = [(i % w, i // w + 1) for i, v in enumerate(g['raw'][n]) if v == 0x040C]
    assert len(cells) == (11 if n.endswith('Entrance') else 123)
    cells.sort(key=lambda p: (p[1], p[0] if (p[1] // 9) % 2 else -p[0]))
    results = []
    for x, y in cells:
        s['walk']((x, y))
        g['frames'](24, 64)
        g['frames'](15)
        assert (s['current'](), s['pos'](), s['facing']()) == (n, (x, y), 2)
        image = out / f'{n}-wall-{x}-{y}.png'
        assert s['lib'].emu_image(os.fsencode(image))
        visible, opaque = visible_pixels(image, s['syms'], s['read'])
        results.append(
            dict(
                map=n, x=x, y=y, facing=2, visible=visible, opaque=opaque, image=image.name, sha256=sha(image)
            )
        )
    return results


def play(s, tour, out, capture, args):
    town, maps, dest = TOURS[tour]
    assert s['current']() == town
    g = s['g']
    frames = s['frames']
    controls, views, checks, walls = [], [], [], []

    def tick(n=60, k=0):
        controls.append([n, k])
        capture.step(frames, n, k)

    g['frames'] = s['frames'] = tick
    if tour == 'whirl':
        s['go']('OlivineCity_HarborOffice')
        enable_survey(s)
        s['go']('JohtoRoute40')
        g['dry_only'] = False
        g['route_cache'].clear()
        s['go']('JohtoRoute41')
        s['go'](maps[0])
        assert g['water_entries'] > 0
        g['dry_only'] = True
        g['route_cache'].clear()
    if tour == 'ice':
        # Stay on dry ground. The shared walk planner has no ice simulator.
        for name in maps:
            w, h = g['size'][name]
            g['fall_cells'].setdefault(name, set()).update(
                (x, y) for y in range(h) for x in range(w) if g['behavior'](name, x, y) == 0x20
            )
    for name in maps:
        print('Entering', name, flush=True)
        s['go'](name)
        assert s['current']() == name
        scenic_walk(s)
        views.append(shot(s, name + '-gallery', out))
        if tour == 'hall' and (args.hall_sweep or args.baseline):
            walls.extend(sweep(s, out))
        if tour in SIGN_TOURS:
            checks.extend(signs(s, out, tour, views, capture if not checks else None))
    s['go'](dest)
    assert s['current']() == dest
    views.append(shot(s, dest + '-exit', out))
    assert s['read'](s['sb']() + 0x1590, 2) == g['choice']
    assert s['read'](s['read']('gPlayerPartyCountPtr'), 1) == g['partycount']
    if walls:
        assert len(walls) == 134
        covered = [v for v in walls if v['visible'] != v['opaque']]
        print('Wall checks', len(walls), 'partial sprites', len(covered), flush=True)
        assert args.baseline or not covered, covered[:3]
    return dict(
        town=town,
        views=views,
        notices=checks,
        walls=walls,
        inputs_frames_and_mask=controls,
        transitions=g['transitions'],
        surf=g['water_entries'],
        exit=dest,
    )


def run(job):
    args, tour = job
    town = TOURS[tour][0]
    out = args.output / tour
    out.mkdir()
    battery = args.saves / (town + '.sav')
    old = sha(battery)
    os.environ['TZ'] = f'UTC{time.gmtime().tm_hour - 12:+d}'
    time.tzset()
    with TemporaryDirectory(dir=args.output) as folder:
        private = Path(folder)
        load = stage(args.game, private)
        copy = private / 'input.sav'
        shutil.copyfile(battery, copy)
        try:
            s = load(copy, args.library, private, args.sha256, local_start=True)
            try:
                capture = Capture(s)
                try:
                    result = play(s, tour, out, capture, args)
                finally:
                    capture.finish()
            except Exception:
                s['lib'].emu_image(os.fsencode(out / 'failed.png'))
                raise
        finally:
            assert old == sha(copy) == sha(battery)
    result.update(
        battery_sha256=old,
        battery_unchanged=True,
        rom_sha256=args.sha256,
        method='mGBA Continue on an old battery copy. Automated button input. '
        'Only random encounters disabled by a test RAM write. '
        'Whirl Islands uses temporary survey desk access and Surf. '
        'Ice Path route stays on solid ground.',
    )

    (out / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print('PASS', tour, len(result['views']), 'frames,', len(result['notices']), 'interactions', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--sha256', required=True)
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--saves', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--jobs', type=int, default=2)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--hall-sweep', action='store_true')
    mode.add_argument('--baseline', action='store_true')
    p.add_argument('tours', nargs='*', default=list(TOURS))
    args = p.parse_args()
    if not __debug__:
        p.error('Run with Python assertions enabled')
    args.game = args.game.resolve()
    assert sha(args.game / 'pokeemerald.gba') == args.sha256
    assert set(args.tours) <= TOURS.keys()
    args.output.mkdir(parents=True)
    with multiprocessing.get_context('spawn').Pool(args.jobs, maxtasksperchild=1) as pool:
        pool.map(run, [(args, tour) for tour in args.tours], chunksize=1)
    assert sha(args.game / 'pokeemerald.gba') == args.sha256


if __name__ == '__main__':
    main()
