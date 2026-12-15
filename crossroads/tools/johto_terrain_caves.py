#!/usr/bin/env python3
"""Paired controller views of Union Cave, the two Alph pockets and Silver.

Uses the same --game, --saves, --sha256 and --library as johto_terrain_tour.py.
Run once with each compiled game and a fresh --output. The second run can take
--before with the first output directory. Requires the Azalea and Blackthorn
battery files. The puzzle rewards and hidden chambers are outside this run.
"""

import argparse
import json
import os
import shutil
import time
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from johto_terrain_tour import HERE, compare, sha, shot, stage

U1, U2, U3 = ('UnionCave_1F', 'UnionCave_2F', 'UnionCave_3F')
STARTS = {'union': 'AzaleaTown', 'silver': 'BlackthornCity'}


class Journey:
    def __init__(self, session, out):
        self.s = session
        self.g = session['g']
        self.out = out
        self.initial = [session['current'](), session['pos']()]
        self.views = []
        self.trace = []
        self.native_safe = self.g['safe']
        self.g['safe'] = self.safe
        self.g['frames'] = self.tick

    def safe(self, name, p):
        # These three maps also use zero elevation on directional thresholds.
        # Match union_cave_visual_smoke's real movement rules on those cells.
        if name in (U1, U2, U3):
            x, y = p
            w, h = self.g['size'][name]
            if 0 <= x < w and 0 <= y < h:
                word = self.g['raw'][name][x + y * w]
                if word >> 12 == 0 and not word & 0xC00:
                    actors = self.g['maps'][name]['object_events']
                    return all((o['x'], o['y']) != p for o in actors)
        return self.native_safe(name, p)

    def tick(self, n=60, k=0):
        self.trace.append([k, n])
        self.s['frames'](n, k)

    def go(self, name, index=None):
        self.s['go'](name, index)
        assert self.s['current']() == name

    def look(self, label, x, y):
        self.s['walk']((x, y))
        assert self.s['pos']() == (x, y)
        self.views.append(shot(self.s, label, self.out))

    def warp(self, index):
        a, b = self.g['warp'](index)
        self.g['transitions'].append([a, b, 'warp'])

    def dry(self, flag):
        self.g['dry_only'] = flag
        self.g['route_cache'].clear()

    def silver(self):
        self.go('LedgerSilverRidge')
        self.look('ridge', 10, 13)
        self.look('ridge-cave', 25, 10)
        self.go('LedgerSilverCave_1F')
        self.look('silver-one-pool', 9, 14)
        self.look('silver-one-sign', 16, 8)
        self.go('LedgerSilverCave_2F')
        self.look('silver-two-lower', 10, 13)
        self.look('silver-two-shelf', 20, 9)
        self.go('LedgerSilverSummit')
        self.look('silver-summit', 14, 17)
        self.go('BlackthornCity')

    def start_surf(self):
        # Existing Survey shortcut while facing the water. All later entries
        # in this session use the normal A interaction at the shore.
        self.tick(16, 128)
        self.tick(30)
        self.s['key'](0x305)
        self.tick(180)
        for _ in range(4):
            self.s['key'](1)
            self.tick(180)
        self.tick(400)
        self.s['close']()
        assert self.s['read']('sJohtoTestAccess', 1)
        assert self.s['read']('gPlayerAvatar', 1) & 8
        self.g['water_entries'] += 1

    def union(self):
        self.go(U1)
        self.look('union-pool', 20, 84)
        self.start_surf()
        self.dry(False)
        self.look('union-surf', 21, 87)
        self.s['walk']((20, 84))
        self.dry(True)
        self.look('union-shelf', 23, 69)
        self.look('union-edge', 28, 57)
        self.look('union-ladder', 7, 27)
        self.warp(0)
        self.look('union-basement', 27, 42)
        self.dry(False)
        self.look('union-lake', 22, 34)
        self.look('union-path', 16, 18)
        for corner, viewpoint in [('Southwest', (14, 6)), ('Northwest', (8, 7))]:
            prefix = 'RuinsOfAlph_' + corner
            self.go(prefix + 'Pocket')
            self.look(corner.lower() + '-ruins', *viewpoint)
            self.go(prefix + 'Chamber')
            self.look(corner.lower() + '-chamber', 5, 7)
            self.go(prefix + 'Pocket')
            self.go(U1)
        self.go(U1, 3)
        self.warp(3)
        self.look('union-basement-south', 5, 60)
        self.warp(1)
        self.look('union-deep', 6, 45)
        self.look('union-deep-surf', 10, 50)
        self.warp(0)
        self.warp(2)
        self.go('JohtoRoute33')


def run(args, name):
    source = args.saves / (STARTS[name] + '.sav')
    original = sha(source)
    assert source.stat().st_size == 131072
    os.environ['TZ'] = f'UTC{time.gmtime().tm_hour - 12:+d}'
    time.tzset()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        copy = folder / 'input.sav'
        shutil.copyfile(source, copy)
        load = stage(args.game, folder)
        s = load(copy, args.library, folder, args.sha256, local_start=True)
        assert s['current']() == STARTS[name]
        tour = Journey(s, args.output)
        getattr(tour, name)()
        assert sha(source) == original == sha(copy)
        assert sha(args.game / 'pokeemerald.gba') == args.sha256
        report = dict(
            initial=tour.initial,
            final=[s['current'](), s['pos']()],
            views=tour.views,
            transitions=tour.g['transitions'],
            movement_inputs=tour.trace,
            rom_sha256=args.sha256,
            source_sha256=original,
            source_unchanged=True,
            surf_entries=tour.g['water_entries'],
            method='Cold Continue from a battery copy at local noon. Controller input '
            'in libmGBA. Temporary Survey Surf via L+R+Select+A in Union Cave. '
            'Encounters suppressed in test RAM. No warp, coordinate or flag '
            'writes. No puzzle rewards or gated hidden rooms accessed.',
        )
        (args.output / (name + '.json')).write_text(json.dumps(report, indent=2) + '\n')
        print(
            'PASS', name, len(tour.views), 'views,', len(report['transitions']), 'map transitions', flush=True
        )


def publish(before, after):
    rows = []
    stats = dict(transitions=0, survey_surf_entries=0)
    with zipfile.ZipFile(after / 'Johto-cave-samples.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
        for name in STARTS:
            label = name + '.json'
            a, b = [json.loads((r / label).read_text()) for r in (before, after)]
            for k in (
                'source_sha256',
                'source_unchanged',
                'surf_entries',
                'initial',
                'final',
                'movement_inputs',
                'transitions',
            ):
                assert a[k] == b[k], (name, k)
            stats['transitions'] += len(b['transitions'])
            stats['survey_surf_entries'] += b['surf_entries']
            for pair in zip(a['views'], b['views'], strict=True):
                info = compare(before, after, pair)
                rows.append({k: v for k, v in info.items() if k not in ('before', 'after')})
            for tag, folder, data in [('before', before, a), ('after', after, b)]:
                assert stats.setdefault(tag, data['rom_sha256']) == data['rom_sha256']
                bundle.write(folder / label, f'{tag}/{label}')
                for view in data['views']:
                    f = view['image']
                    bundle.write(folder / f, f'{tag}/{f}')
        stats.update(
            maps=len({p['map'] for p in rows}),
            views=len(rows),
            changed=sum(p['changed_pixels'] > 0 for p in rows),
        )
        summary = json.dumps(dict(stats=stats, paired=rows), indent=2) + '\n'
        (after / 'paired.json').write_text(summary)
        bundle.writestr('paired.json', summary)
    print(json.dumps(stats, indent=2))


def main():
    import multiprocessing

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=HERE.parents[1])
    p.add_argument('--sha256', required=True)
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--saves', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--before', type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error('Run with Python assertions enabled')
    args.game = args.game.resolve()
    args.output.mkdir(parents=True)
    with multiprocessing.get_context('spawn').Pool(2, maxtasksperchild=1) as pool:
        pool.starmap(run, [(args, name) for name in STARTS], chunksize=1)
    if args.before:
        publish(args.before, args.output)


if __name__ == '__main__':
    main()
