#!/usr/bin/env python3
"""Repeat daylight controller tours from copies of nine prior battery saves.

Prepare a private folder with one 128 KiB battery per starting town. The names
are the top-level JSON keys followed by ".sav". Each save needs to continue
outdoors in its town with access to the public roads. Run in a matching source
checkout, once per ROM, using a new output folder for each run.

    python3 crossroads/tools/johto_terrain_tour.py --library BRIDGE \
        --saves SAVE_DIR --sha256 OLD_HASH --output BEFORE
    python3 crossroads/tools/johto_terrain_tour.py --library BRIDGE \
        --saves SAVE_DIR --sha256 NEW_HASH --output AFTER --before BEFORE

Each worker uses the normal Continue menu. Only encounter suppression writes
test RAM. The survey desk enables temporary access through its own script.
No emulator snapshots or save data are published in either output.
"""

import argparse
import base64
import hashlib
import json
import multiprocessing
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
TOURS = json.loads((HERE / 'johto_terrain_shots.json').read_text())
TEMPLATE = HERE / 'johto_terrain_compare.html'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(game, private):
    """An isolated driver root also works with a proof tree pointing at shared tools."""
    tools = private / 'crossroads' / 'tools'
    tools.mkdir(parents=True)
    real = game / 'crossroads' / 'tools'
    # Network driver resolves its own file location to find the ROM and symbols.
    shutil.copyfile(real / 'johto_network_smoke.py', tools / 'johto_network_smoke.py')
    for name in (
        'pokeemerald.gba',
        'pokeemerald.elf',
        'data',
        'src',
        'crossroads/hgss',
        'crossroads/tools/olivine_save_smoke.py',
    ):
        (private / name).symlink_to(game / name)
    sys.path.insert(0, str(real))
    import qa10_city_runtime

    qa10_city_runtime.ROOT = private
    return qa10_city_runtime.load


def enable_survey(s):
    g, read = s['g'], s['read']
    assert s['current']() == 'OlivineCity_HarborOffice'
    assert not read('sJohtoTestAccess', 1)
    flags = s['memory'](s['sb']() + 0x1270, 300)
    s['walk']((1, 6))
    g['frames'](1, 64)
    g['frames'](20)
    s['key'](1)
    g['frames'](180)
    s['close']()
    assert read('sJohtoTestAccess', 1) == 1
    assert s['memory'](s['sb']() + 0x1270, 300) == flags


def shot(s, label, out):
    from player_sprite_visibility import visible_pixels

    s['frames'](75)
    image = out / (label + '.png')
    assert s['lib'].emu_image(os.fsencode(image))
    rgb = Image.open(image).convert('RGB')
    assert rgb.size == (240, 160)
    colors = rgb.getcolors(65536)
    assert len(colors) > 12 and all(c != (255, 0, 255) for _, c in colors)
    visible, opaque = visible_pixels(image, s['syms'], s['read'])
    assert visible, ('Player entirely hidden', label)
    return dict(
        label=label,
        map=s['current'](),
        position=list(s['pos']()),
        facing=s['facing'](),
        image=image.name,
        sha256=sha(image),
        visible=visible,
        opaque=opaque,
    )


def play(s, steps, out):
    frames, read, g = s['frames'], s['read'], s['g']
    views, trace = [], []
    first = s['current'](), s['pos']()
    assert first[0] == steps[0], ('Unexpected starting town', first, steps[0])

    def tick(n=60, k=0):
        trace.append([k, n])
        frames(n, k)

    # Trace the network harness during travel. Each still also has the same
    # 75-frame idle settle time, kept separate from movement inputs.
    g['frames'] = tick
    for step in steps:
        if step == '@survey':
            enable_survey(s)
        elif step == '@water':
            assert read('sJohtoTestAccess', 1)
            g['dry_only'] = False
            g['route_cache'].clear()
        elif isinstance(step, str):
            s['go'](step)
            assert s['current']() == step
        else:
            label, x, y = step
            s['walk']((x, y))
            assert s['pos']() == (x, y)
            views.append(shot(s, label, out))
    assert read(s['sb']() + 0x1590, 2) == g['choice']
    assert read(read('gPlayerPartyCountPtr'), 1) == g['partycount']
    if '@water' in steps:
        assert g['water_entries'] > 0
    return dict(
        initial=first,
        final=[s['current'](), s['pos']()],
        views=views,
        transitions=g['transitions'],
        survey_surf_entries=g['water_entries'],
        movement_inputs=trace,
        settle_frames=75,
    )


def run(job):
    args, town = job
    output = args.output / town
    output.mkdir()
    battery = args.saves / (town + '.sav')
    battery_sha = sha(battery)
    # Local wall time is noon in this worker only. Do not edit the battery RTC.
    os.environ['TZ'] = f'UTC{time.gmtime().tm_hour - 12:+d}'
    time.tzset()
    with TemporaryDirectory() as directory:
        private = Path(directory)
        load = stage(args.game, private)
        copy = private / 'continue.sav'
        shutil.copyfile(battery, copy)
        try:
            session = load(copy, args.library, private, args.sha256, local_start=True)
            info = play(session, TOURS[town], output)
            assert sha(copy) == battery_sha
        finally:
            assert sha(battery) == battery_sha
    info.update(
        rom_sha256=args.sha256,
        battery_sha256=battery_sha,
        battery_unchanged=True,
        hour=12,
        method='Copied old battery Continue in libmGBA. Controller travel. '
        'Random encounters suppressed in test RAM. No position, '
        'warp, facing or save flag writes by the harness.',
    )
    (output / 'results.json').write_text(json.dumps(info, indent=2) + '\n')
    print('PASS', town, len(info['views']), 'views,', len(info['transitions']), 'transitions', flush=True)


def compare(before, after, pair):
    first, second = pair
    for k in ('map', 'position', 'facing', 'label', 'image', 'opaque'):
        assert first[k] == second[k], (k, first, second)
    # Grass, rain and actors can cover Joe. Respect those original overlaps.
    assert second['visible'] >= first['visible'], (first, second)
    item = {k: second[k] for k in ('label', 'map', 'position', 'facing', 'opaque', 'visible')}
    images = []
    for key, folder, v in (('before', before, first), ('after', after, second)):
        path = folder / v['image']
        assert sha(path) == v['sha256']
        images.append(Image.open(path).convert('RGB'))
        item[key] = 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode()
    delta = ImageChops.difference(*images)
    red, green, blue = delta.split()
    maximum = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    item['changed_pixels'] = 240 * 160 - maximum.histogram()[0]
    return item


def publish(before, after):
    """Compare only runs that repeated every journey from the same old batteries."""
    pairs = []
    stats = dict(saves=len(TOURS), transitions=0, surf=0)
    for town in TOURS:
        old, new = before / town, after / town
        a, b = (json.loads((p / 'results.json').read_text()) for p in (old, new))
        for key in (
            'initial',
            'final',
            'battery_sha256',
            'transitions',
            'movement_inputs',
            'hour',
            'settle_frames',
            'survey_surf_entries',
        ):
            assert a[key] == b[key], ('Replay changed', town, key)
        for label, report in [('before', a), ('after', b)]:
            assert report['battery_unchanged']
            assert stats.setdefault(label, report['rom_sha256']) == report['rom_sha256']
        stats['transitions'] += len(b['transitions'])
        stats['surf'] += b['survey_surf_entries']
        for pair in zip(a['views'], b['views'], strict=True):
            pairs.append(dict(tour=town, **compare(old, new, pair)))
    maps = {p['map'] for p in pairs}
    assert all(f'JohtoRoute{n}' in maps for n in range(29, 49))
    assert (set(TOURS) | {'CherrygroveCity'}).issubset(maps)
    stats.update(maps=len(maps), views=len(pairs), changed=sum(p['changed_pixels'] > 0 for p in pairs))
    doc = TEMPLATE.read_text().replace('/*SPEC*/{}', json.dumps(stats))
    doc = doc.replace('/*PAIRS*/[]', json.dumps(pairs, separators=(',', ':')))
    (after / 'Johto-side-by-side.html').write_text(doc)
    summary = dict(
        summary=stats, pairs=[{k: v for k, v in p.items() if k not in ('before', 'after')} for p in pairs]
    )
    (after / 'Johto-pairs.json').write_text(json.dumps(summary, indent=2) + '\n')
    with zipfile.ZipFile(after / 'Johto-screens-and-traces.zip', 'w', zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(after / 'Johto-pairs.json', 'Johto-pairs.json')
        for label, root in [('before', before), ('after', after)]:
            for town in TOURS:
                folder = root / town
                bundle.write(folder / 'results.json', f'{label}/{town}/results.json')
                for view in json.loads((folder / 'results.json').read_text())['views']:
                    name = view['image']
                    bundle.write(folder / name, f'{label}/{town}/{name}')
    print(json.dumps(stats, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--game', type=Path, default=HERE.parents[1], help='Game root with compiled .gba and .elf'
    )
    parser.add_argument('--library', type=Path, required=True, help='libmGBA bridge shared library')
    parser.add_argument('--saves', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', type=Path, required=True, help='New directory for the captures')
    parser.add_argument('--before', type=Path, help='Compare to a previous output directory')
    parser.add_argument('--jobs', type=int, default=2)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with Python assertions enabled')
    args.game = args.game.resolve()
    assert sha(args.game / 'pokeemerald.gba') == args.sha256
    for town in TOURS:
        battery = args.saves / (town + '.sav')
        assert battery.stat().st_size == 131072, battery
    args.output.mkdir(parents=True)
    # The native bridge is a singleton. Give each cold boot a fresh process.
    with multiprocessing.get_context('spawn').Pool(args.jobs, maxtasksperchild=1) as pool:
        pool.map(run, [(args, town) for town in TOURS], chunksize=1)
    assert sha(args.game / 'pokeemerald.gba') == args.sha256
    if args.before:
        publish(args.before, args.output)


if __name__ == '__main__':
    main()
