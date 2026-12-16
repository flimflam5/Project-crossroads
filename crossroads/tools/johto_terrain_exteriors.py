#!/usr/bin/env python3
"""Supplementary tours to the park, port, lookout, Frontier and Safari fields.

Supply the same inputs as johto_terrain_tour.py and a separate new output.
The twenty-two exteriors use five normal battery Continues. No Surf or story
fixtures are required. These are selected views, not exhaustive collision tests.
"""

import argparse
import json
import multiprocessing
import os
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from johto_terrain_tour import HERE, play, sha, stage

# Walking order through the twelve connected Safari habitats. Wetlands is
# the approach map, and Wetland is the distinct final marsh habitat.
HABITATS = [
    ('Plains', 16, 13),
    ('Swamp', 12, 12),
    ('Marshland', 13, 14),
    ('Wasteland', 13, 14),
    ('Desert', 13, 7),
    ('Peak', 15, 11),
    ('Mountain', 15, 11),
    ('RockyBeach', 18, 14),
    ('Wetland', 18, 11),
    ('Meadow', 11, 16),
    ('Forest', 14, 14),
    ('Savannah', 18, 14),
]
SAFARI = []
for i, (habitat, x, y) in enumerate(HABITATS):
    SAFARI.extend(['Safari' + habitat, (f'safari-{i:02d}-{habitat}', x, y)])
TRIPS = {
    'OlivineCity': [
        'OlivineCity_PortQuay',
        ('quay', 16, 17),
        ('quay-berth', 24, 25),
        'OlivineCity',
        'OlivineCity_Lighthouse_Balcony',
        ('lookout', 14, 9),
        ('lookout-west', 8, 13),
        'OlivineCity',
        'FrontierPromenade',
        ('promenade', 17, 13),
        'FrontierCourtGardens',
        ('garden', 21, 21),
        ('garden-north', 21, 9),
        'FrontierPromenade',
    ],
    'CianwoodCity': [
        'SafariZoneGate',
        ('safari-gate', 15, 17),
        'SafariWetlands',
        ('safari-walkway', 17, 21),
        *SAFARI,
        'SafariWetlands',
        'SafariZoneGate',
    ],
    'GoldenrodCity': [
        'NationalPark',
        ('park-pool', 15, 25),
        ('park-main', 21, 17),
        'JohtoAthleticGrounds',
        ('athletic-dome', 16, 13),
        ('athletic-field', 11, 21),
        'NationalPark',
    ],
    'EcruteakCity': [
        'BellchimeTrail',
        ('trail-west', 18, 13),
        ('trail-bend', 31, 17),
        ('trail-east', 36, 21),
        'EcruteakCity',
    ],
    'VioletCity': [
        'RuinsOfAlph',
        ('ruins-lab', 25, 33),
        ('ruins-north', 15, 17),
        'VioletCity',
    ],
}


def run(job):
    args, town = job
    dest = args.output / town
    dest.mkdir()
    source = args.saves / (town + '.sav')
    assert source.stat().st_size == 131072
    old = sha(source)
    os.environ['TZ'] = f'UTC{time.gmtime().tm_hour - 12:+d}'
    time.tzset()
    with TemporaryDirectory() as tmp:
        private = Path(tmp)
        copy = private / 'local.sav'
        shutil.copyfile(source, copy)
        load = stage(args.game, private)
        s = load(copy, args.library, private, args.sha256, local_start=True)
        report = play(s, [town, *TRIPS[town]], dest)
        assert old == sha(copy) == sha(source)
        assert sha(args.game / 'pokeemerald.gba') == args.sha256
        assert not report['survey_surf_entries']
    report.update(
        rom_sha256=args.sha256,
        battery_sha256=old,
        battery_unchanged=True,
        method='Daylight libmGBA controller tour on foot after Continue with '
        'an earlier battery copy. Random battles suppressed in test '
        'RAM. No warp, flag, coordinate or direction writes.',
    )
    (dest / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    print('PASS', town, len(report['views']), 'views,', len(report['transitions']), 'transitions', flush=True)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=HERE.parents[1])
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--saves', type=Path, required=True)
    p.add_argument('--sha256', required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--jobs', type=int, default=2)
    p.add_argument('--town', choices=TRIPS, help='Optional single focused tour')
    args = p.parse_args()
    if not __debug__:
        p.error('Run with Python assertions enabled')
    args.game = args.game.resolve()
    args.output.mkdir(parents=True)
    towns = [args.town] if args.town else list(TRIPS)
    with multiprocessing.get_context('spawn').Pool(args.jobs, maxtasksperchild=1) as pool:
        reports = pool.map(run, [(args, n) for n in towns], chunksize=1)
    maps = sorted({v['map'] for r in reports for v in r['views']})
    if not args.town:
        assert len(maps) == 22, maps
    result = dict(
        rom_sha256=args.sha256,
        maps=maps,
        views=sum(len(r['views']) for r in reports),
        transitions=sum(len(r['transitions']) for r in reports),
    )
    (args.output / 'index.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
