#!/usr/bin/env python3
"""Controller trip from a genuine earlier wetland battery through all Safari trails."""

import argparse
import hashlib
import shutil
from pathlib import Path

from build_johto_habitats import ENTRANCE, OWNED
from player_sprite_visibility import visible_pixels
from qa10_city_runtime import load
from safari_coast_controller_smoke import Tour, UP, DOWN, LEFT, RIGHT
from validate_safari_habitats import lanes

# The middle of each shot is a dry, level walking cell. Obstacles include
# trunks, stone bases, shorelines, rocks and the forest boundary.
CHECKS = {
    'SafariPlains': ((16, 13), (16, 6)),
    'SafariSwamp': ((12, 12), (17, 11)),
    'SafariMarshland': ((13, 14), (13, 5)),
    'SafariWasteland': ((13, 14), (9, 13)),
    'SafariDesert': ((13, 7), (14, 10)),
    'SafariPeak': ((15, 11), (12, 8)),
    'SafariMountain': ((15, 11), (17, 14)),
    'SafariRockyBeach': ((18, 14), (7, 17)),
    'SafariWetland': ((18, 11), (17, 13)),
    'SafariMeadow': ((11, 16), (12, 5)),
    'SafariForest': ((14, 14), (9, 11)),
    'SafariSavannah': ((18, 14), (20, 14)),
}
JOURNEY = (
    'Wetlands', 'Plains', 'Swamp', 'Marshland', 'Wasteland', 'Desert',
    'Peak', 'Mountain', 'RockyBeach', 'Wetland', 'Meadow', 'Plains',
    'Forest', 'Savannah', 'Forest', 'Plains', 'Wetlands',
)


class Walk(Tour):
    def directions(self, name):
        self.display(name, self.game['maps'][name]['bg_events'], 'sign')

    def visible(self, name):
        self.shot(name)
        visible, total = visible_pixels(self.session['out']/(name+'.png'),
                                        self.session['syms'], self.read)
        assert visible == total, (name, visible, total)
        self.log('All opaque player pixels visible', opaque_pixels=total)

    def trial(self, a, point, b, target, direction):
        if direction == 'up':
            out, back = UP, DOWN
            step = (point[0], point[1]+1)
            release = (target[0], target[1]-1)
            facing = (2, 1)
        else:
            out, back = RIGHT, LEFT
            step = (point[0]-1, point[1])
            release = (target[0]+1, target[1])
            facing = (4, 3)
        self.walk(point)

        def cross():
            self.tick(out, 36)
            assert (self.current(), self.pos(), self.session['facing']()) == (b, target, facing[0])
            self.walk(release)
            self.walk(target)
            self.tick(back, 36)
            assert (self.current(), self.pos(), self.session['facing']()) == (a, point, facing[1])
            self.walk(step)

        if a == ENTRANCE and point == (20, 0):
            self.capture('wetland-trail-both-ways', cross)
        else:
            cross()
        self.log('Trail in both directions with correct arrivals, facing and walk-away',
                 source=point, destination=b, arrival=target)

    def bump(self, name, point):
        word = self.game['raw'][name][point[1]*32+point[0]]
        assert word & 0xC00 or word >> 12 == 1, (name, point, hex(word))
        count = 0
        for start, key in self.free_sides(name, point):
            self.walk(start)
            self.tick(key, 42)
            assert self.pos() == start and self.current() == name
            count += 1
        assert count, (name, point)
        self.log('Foot collision from each open side', target=point,
                 metatile=hex(word), approaches=count)

    def surf(self):
        self.walk((18, 13))
        self.tick(UP, 30)
        assert self.pos() == (18, 13)
        # Use the project's existing L + R + Select + A survey shortcut.
        self.session['key'](0x305)
        self.frames(180)
        self.shot('RockyBeach-survey-prompt')
        for _ in range(4):
            self.session['key'](1)
            self.frames(180)
        self.frames(400)
        self.session['close']()
        assert self.read('sJohtoTestAccess', 1) and self.read('gPlayerAvatar', 1) & 8
        assert self.pos() == (18, 12)
        self.tick(UP, 36)
        assert self.pos() == (18, 12), 'reef failed to block Surf'
        self.shot('RockyBeach-reef')
        self.walk((18, 13))
        assert not self.read('gPlayerAvatar', 1) & 8
        self.log('Survey Surf, reef collision and return to the planks')

    def run(self):
        assert self.current() == ENTRANCE
        assert set(CHECKS) == set(OWNED)
        self.walk((20, 9))
        self.shot('Wetlands-after-y9')
        self.display(ENTRANCE, self.game['maps'][ENTRANCE]['bg_events'][-1:], 'trailhead')
        self.walk((20, 4))
        self.visible('Wetlands-after-y4')
        self.walk((20, 2))
        self.shot('Wetlands-after-y2')
        visited = set()
        attempts = 0
        for current, destination in zip(JOURNEY, JOURNEY[1:]):
            name, peer = 'Safari'+current, 'Safari'+destination
            assert self.current() == name
            if name not in visited:
                visited.add(name)
                if name != ENTRANCE:
                    spot, obstacle = CHECKS[name]
                    self.walk(spot)
                    self.visible(name)
                    if name == 'SafariRockyBeach':
                        self.surf()
                        self.walk(spot)
                    self.frames(60)
                    self.save(name+'-save')
                    self.walk_away(name)
                    self.directions(name)
                    self.display(name, self.game['maps'][name]['object_events'], 'visitor')
                    self.bump(name, obstacle)
                for case in lanes():
                    if case[0] == name:
                        self.trial(*case)
                        attempts += 1
            connection = next(c for c in self.game['maps'][name]['connections']
                              if c['map'] == self.game['maps'][peer]['id'])
            self.game['border'](connection)
            assert self.current() == peer
        assert attempts == 54 and visited == set(OWNED) | {ENTRANCE}
        self.walk((20, 20))
        self.visible('Wetlands-return')
        self.log('Complete dry circuit and return', habitats=len(visited)-1, paired_lanes=attempts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--library', type=Path, required=True)
    p.add_argument('--rom-sha256', required=True)
    p.add_argument('--revision', required=True)
    opts = p.parse_args()
    out = opts.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    battery = out/'input-copy.sav'
    assert battery != opts.save.resolve()
    digest = hashlib.sha256(opts.save.read_bytes()).hexdigest()
    shutil.copyfile(opts.save, battery)
    session = load(battery, opts.library, out, opts.rom_sha256, opts.revision, local_start=True)
    tour = Walk(session)
    detail = dict(controller_checks=tour.results, setup=(
        'Copied prior wetland battery. Native cold Continue, directions, interactions and menu saves '
        'on the ROM identified here. L+R+Select+A used the existing Survey Surf dialogue.  The only test RAM change suppresses random encounters.'))
    try:
        tour.run()
    except Exception as error:
        session['shot']('failure')
        session['finish'](detail, error=repr(error))
        raise
    finally:
        assert hashlib.sha256(opts.save.read_bytes()).hexdigest() == digest
    session['finish'](detail)


if __name__ == '__main__':
    main()
