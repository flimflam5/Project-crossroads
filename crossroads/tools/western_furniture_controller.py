#!/usr/bin/env python3
"""Check Joe in front of the two plants and counter on a frozen ROM."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

from player_sprite_visibility import visible_pixels


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--save', type=Path, required=True, help='Route 34 battery copy')
    parser.add_argument('--pier', type=Path, required=True, help='Frontier promenade battery copy')
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--before', action='store_true', help='Record clipping on the previous build')
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    rom = root/'pokeemerald.gba'
    assert digest(rom)==args.sha256
    out.mkdir(exist_ok=False,parents=True)
    runner = root/'crossroads/tools/johto_network_smoke.py'
    setup,split,_ = runner.read_text().partition('plans=json.loads(')
    assert split
    rows=[]
    with tempfile.TemporaryDirectory(prefix='western-fixtures-') as td:
        trial = Path(td)/'input.sav'
        for old,src,dst,points in (
            (args.save,'JohtoRoute34','JohtoRoute34_DayCare', ((12,3,0x719),(2,6,0x705))),
            (args.pier,'FrontierPromenade','FrontierVisitorGallery', ((1,11,0x622),(16,11,0x622))),
        ):
            copy_sha = digest(old)
            shutil.copyfile(old,trial)
            sys.argv = [runner.name,'--save',str(trial),'--output',str(Path(td)/src),'--library',str(args.library.resolve())]
            g = {'__name__':'__main__','__file__':str(runner)}
            exec(compile(setup,str(runner),'exec'),g)
            sys.excepthook = sys.__excepthook__
            g['dry_only']=True
            assert g['current']()==src
            g['warp'](0)
            assert g['current']()==dst
            for x,y,tile in points:
                w = g['size'][dst][0]
                assert g['raw'][dst][(y-1)*w+x]==tile
                g['walk']((x,y))
                g['frames'](32,64)
                g['frames'](25)
                assert g['pos']()==(x,y) and g['current']()==dst
                filename = out/f'{dst}-{x}-{y}.png'
                assert g['lib'].emu_image(str(filename).encode())
                visible,total = visible_pixels(filename,g['syms'],g['read'])
                rows.append(dict(map=dst,x=x,y=y,above=hex(tile),visible=visible,total=total,save_sha256=copy_sha))
                print(rows[-1],flush=True)
                if not args.before:
                    assert visible == total, rows[-1]
            g['warp'](0)
            assert g['current']()==src and digest(old)==copy_sha
    assert digest(rom)==args.sha256
    (out/'furniture.json').write_text(json.dumps(dict(rom_sha256=args.sha256,baseline=args.before,
         rows=rows,method='Cold Continue with copied batteries, native input, encounters disabled in test RAM.'),indent=2)+'\n')


if __name__ == '__main__':
    main()
