#!/usr/bin/env python3
"""Normal-controller Route 33 pavement visibility and tree collision check.

Requires a matching built ROM/ELF, mGBA bridge and a disposable old battery.
This focused test is dry land only; random encounters are suppressed only in
the running emulator. Outputs contain a copied battery and snapshots: keep
them private. Use --expect occluded to reproduce the released defect, and
--expect visible on the corrected candidate. Screenshots are native 240x160.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument('--save', type=Path, required=True)
p.add_argument('--library', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--rom-sha256', required=True)
p.add_argument('--expect', choices=('visible', 'occluded'), required=True)
a = p.parse_args()
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(R / 'pokeemerald.gba') == a.rom_sha256, 'Wrong ROM'
source_hash = digest(a.save)
a.output.mkdir(parents=True, exist_ok=True)
copy = a.output / 'input-copy.sav'
assert copy.resolve() != a.save.resolve()
shutil.copyfile(a.save, copy)
sys.path.insert(0, str(R / 'crossroads/tools'))
sys.argv = ['johto_network_smoke.py', '--save', str(copy), '--library', str(a.library), '--output', str(a.output / 'tour'), '--targets', '']
network = R / 'crossroads/tools/johto_network_smoke.py'
source = network.read_text()
# The generic tour visits the Survey desk. This Route 33 test is dry land
# only: routing to the desk can itself require Surf on the cave network.
start = source.index("access_before=read('sJohtoTestAccess',1)")
end = source.index('for n in targets:', start)
source = source[:start] + source[end:]
assert source.count("go('OlivineCity')\nend=") == 1
source = source.replace("go('OlivineCity')\nend=", 'end=', 1)
d = {'__name__': '__main__', '__file__': str(network)}
exec(compile(source, str(network), 'exec'), d)
d['dry_only'] = True
go, walk, read, frames, pos, current, lib, syms = (d[n] for n in ('go', 'walk', 'read', 'frames', 'pos', 'current', 'lib', 'syms'))
go('JohtoRoute33')

from player_sprite_visibility import visible_pixels

results = []
for row in (15, 16, 17):
    walk((7, row))
    assert current() == 'JohtoRoute33' and pos() == (7, row)
    samples = []
    for i in range(30):
        frames(2)
        f = a.output / f'pavement-{row}-{i:02}.png'
        assert lib.emu_image(str(f).encode())
        samples.append((*visible_pixels(f,syms,read), str(f.name)))
    # Rain may mask isolated pixels for a frame; require a fully visible sample
    # for the fix, or persistent substantial obstruction for reproduction.
    best = max(samples, key=lambda sample: sample[0] / sample[1])
    if a.expect == 'visible':
        assert best[0] == best[1], ('pavement hides player', row, best)
    else:
        assert best[0] * 4 < best[1] * 3, ('expected persistent obstruction', row, best)
    results.append(dict(case='pavement_visibility', position=[7,row], visible=best[0], expected=best[1], screenshot=best[2]))

# Cross the centre of the transition from all four adjacent walkable cells.
# Retain actual walking frames so the owner can inspect foreground order during
# movement as well as the stationary samples above. The optional MP4 is made
# only when ffmpeg is installed; the original native frames remain available.
movement_frames = a.output / 'transition-walk-frames'
movement_frames.mkdir(exist_ok=True)
original_frames = walk.__globals__['frames']
frame_number = 0
def recorded_frames(n=60, k=0):
    global frame_number
    while n:
        step = min(n, 4)
        original_frames(step, k)
        n -= step
        assert lib.emu_image(str(movement_frames / f'{frame_number:04}.png').encode())
        frame_number += 1
for approach in ((6,16), (8,16), (7,15), (7,17)):
    walk(approach)
    walk.__globals__['frames'] = recorded_frames
    try:
        walk((7,16))
    finally:
        walk.__globals__['frames'] = original_frames
    assert pos() == (7,16), ('paving approach failed', approach, pos())
    results.append(dict(case='pavement_approach', approach=list(approach), arrival=[7,16]))
if shutil.which('ffmpeg'):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','15','-i',str(movement_frames/'%04d.png'),'-pix_fmt','yuv420p',str(a.output/'transition-walk.mp4')], check=True)

# Apricorn trees are object events, not solid trunk tiles. Push into every
# reachable side of each separately and verify ordinary controller movement is
# blocked. Do not demand the same sprite foreground order as paving: canopy
# overlap can be intentional, depending on which side of the tree Joe stands.
for event in d['maps']['JohtoRoute33']['object_events']:
    if 'APRICORN' not in event['graphics_id']:
        continue
    x, y = event['x'], event['y']
    attempts = []
    for dx,dy,key in ((0,-1,128),(0,1,64),(-1,0,16),(1,0,32)):
        target = (x+dx, y+dy)
        if not d['safe']('JohtoRoute33', target) or d['path']('JohtoRoute33', target) is None:
            continue
        walk(target)
        frames(32, key)
        frames(30)
        assert pos() == target, ('walked through Apricorn tree', event['graphics_id'], target, pos())
        f = a.output / f"tree-{x}-{y}-from-{dx}-{dy}.png"
        assert lib.emu_image(str(f).encode())
        attempts.append([dx,dy])
    assert attempts, ('tree has no reachable side', event['graphics_id'])
    results.append(dict(case='tree_collision', tree=[x,y], accessible_sides=attempts))

assert digest(a.save) == source_hash, 'Input battery changed'
(a.output / 'results.json').write_text(json.dumps(dict(rom_sha256=a.rom_sha256, expectation=a.expect, cases=results), indent=2)+'\n')
print('PASS Route 33 pavement visibility and accessible Apricorn sides:', len(results), 'cases', flush=True)
