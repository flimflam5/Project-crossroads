#!/usr/bin/env python3
"""Controller-only Safari coast round trips, block attempts, signs and battery saves."""

import argparse
import hashlib
import shutil
from pathlib import Path

from build_johto_safari import OWNED, SEAMS
from qa10_city_runtime import load

UP, DOWN, LEFT, RIGHT = 64, 128, 32, 16
MOVES = ((0, -1, UP), (0, 1, DOWN), (-1, 0, LEFT), (1, 0, RIGHT))
PAIRS = (
    ('CianwoodCity', 6, 'CliffEdgeGate_1F', 0),
    ('CliffEdgeGate_1F', 1, 'JohtoRoute47', 0),
    ('JohtoRoute47', 1, 'CliffCave_1F', 1),
    ('JohtoRoute47', 2, 'CliffCave_2F', 1),
    ('CliffCave_1F', 0, 'CliffCave_2F', 0),
    ('SafariZoneGate', 0, 'SafariReception', 0),
    ('SafariWetlands', 0, 'SafariFieldStation', 0),
    ('JohtoRoute47', 3, 'CliffObservatory_1F', 0),
    ('CliffObservatory_1F', 1, 'CliffObservatory_2F', 0),
    ('SafariZoneGate', 1, 'SafariGateClinic', 0),
    ('SafariZoneGate', 2, 'SafariGateMart', 0),
)
BLOCKS = {
    'JohtoRoute47': ((14, 12), (34, 10), (18, 23), (2, 30)),
    'JohtoRoute48': ((3, 4), (8, 18), (10, 0)),
    'CliffEdgeGate_1F': ((4, 12), (12, 17)),
    'CliffCave_1F': ((15, 12), (9, 19)),
    'CliffCave_2F': ((7, 13), (16, 17)),
    'SafariZoneGate': ((12, 23), (15, 23), (25, 25)),
    'SafariReception': ((2, 6), (10, 7), (11, 2)),
    'SafariWetlands': ((27, 14), (29, 14), (25, 33)),
    'SafariFieldStation': ((10, 7), (10, 8), (2, 3)),
    'CliffObservatory_1F': ((2, 7), (10, 7)),
    'CliffObservatory_2F': ((2, 7), (10, 7)),
    'SafariGateClinic': ((7, 3),),
    'SafariGateMart': ((2, 3), (6, 4)),
}
SHOTS = {
    'JohtoRoute47': (24, 16), 'JohtoRoute48': (14, 20), 'CliffEdgeGate_1F': (12, 16),
    'CliffCave_1F': (21, 5), 'CliffCave_2F': (18, 9), 'SafariZoneGate': (16, 16),
    'SafariReception': (7, 7), 'SafariWetlands': (20, 20), 'SafariFieldStation': (7, 8),
    'CliffObservatory_1F': (8, 7), 'CliffObservatory_2F': (8, 6),
    'SafariGateClinic': (7, 5), 'SafariGateMart': (4, 4),
}


class Tour:
    def __init__(self, session):
        self.session = session
        self.game = session['d']
        self.harness = session['g']
        self.results = []
        self.current = session['current']
        self.pos = session['pos']
        self.go = session['go']
        self.walk = session['walk']
        self.read = session['read']
        self.shot = session['shot']
        self.capture = session['capture']
        self.save = session['save_continue']

    def frames(self, duration, button=0):
        self.harness['frames'](duration, button)

    def tick(self, button, duration=80):
        self.frames(16, button)
        self.frames(duration)

    def log(self, case, **details):
        self.results.append(dict(check=case, map=self.current(), point=self.pos(), **details))
        print(case, self.current(), self.pos(), details, flush=True)

    def dry(self, name, point):
        x, y = point
        w, h = self.game['size'][name]
        return (0 <= x < w and 0 <= y < h and self.game['safe'](name, point)
                and self.game['raw'][name][y * w + x] >> 12 == 3)

    def free_sides(self, name, point):
        x, y = point
        for dx, dy, button in MOVES:
            start = x - dx, y - dy
            if self.dry(name, start) and start not in self.game['active_warps'](name):
                yield start, button

    def survey_coast(self):
        # Native local survey staff enable the one explicit Surf case. An
        # Olivine starting battery also exercises the complete sea crossing.
        local = self.current() == 'CianwoodCity'
        desk = 'CianwoodCity_PokemonCenter_1F' if local else 'OlivineCity_HarborOffice'
        self.go(desk)
        self.walk((2, 4) if local else (1, 6))
        self.frames(1, UP)
        self.frames(20)
        self.session['key'](1)
        self.frames(180)
        self.session['close']()
        assert self.read('sJohtoTestAccess', 1)
        self.harness['dry_only'] = False
        self.harness['route_cache'].clear()
        self.go('CianwoodCity')
        self.walk(self.session['clear_point']('CianwoodCity', (24, 22)))
        assert not self.read('gPlayerAvatar', 1) & 8
        self.harness['dry_only'] = True
        self.harness['route_cache'].clear()
        case = 'Local old battery Continue and survey desk' if local else 'Cianwood arrival from old Olivine battery by normal play'
        self.log(case)

    def walk_away(self, name):
        initial = self.pos()
        leave = next((pt for pt, _ in self.free_sides(name, initial)
                      if self.game['path'](name, pt) is not None), None)
        assert leave is not None, (name, initial)
        self.walk(leave)
        assert self.pos() == leave
        return leave

    def threshold(self, name, index, dest, dest_index, label):
        assert self.current() == name
        self.game['warp'](index)
        assert self.current() == dest
        back = self.game['maps'][dest]['warp_events'][dest_index]
        arrived = self.pos()
        assert arrived in ((back['x'], back['y']), (back['x'], back['y'] + 1)), (
            name, index, dest, arrived, back)
        facing = self.session['facing']()
        behavior = self.game['behavior'](dest, back['x'], back['y'])
        expected_facing = {0x60: 1, 0x69: 1, 0x65: 2}.get(behavior)
        assert facing in (1, 2, 3, 4), (dest, arrived, facing)
        if expected_facing is not None:
            assert facing == expected_facing, (dest, arrived, facing, expected_facing)
        self.frames(20)
        assert self.current() == dest and self.pos() == arrived
        self.log(label, from_map=name, from_warp=index, native_facing=facing,
                 arrival=arrived, walk_away=self.walk_away(dest))

    def doors(self):
        for name, index, dest, dest_index in PAIRS:
            self.go(name)
            def round_trip():
                self.threshold(name, index, dest, dest_index, 'Door or ladder forward')
                self.threshold(dest, dest_index, name, index, 'Door or ladder return')
            if (name, dest) in {
                ('CliffCave_1F', 'CliffCave_2F'), ('SafariWetlands', 'SafariFieldStation'),
                ('SafariZoneGate', 'SafariReception'),
            }:
                w = self.game['maps'][name]['warp_events'][index]
                approach = next((pt for pt, _ in self.free_sides(name, (w['x'], w['y']))
                                 if self.game['path'](name, pt) is not None))
                self.walk(approach)
                self.capture(f'{name}-{dest}-roundtrip', round_trip)
            else:
                round_trip()

        for name, gate_warp in (('SafariGateClinic', 1), ('SafariGateMart', 2)):
            self.go('SafariZoneGate')
            self.threshold('SafariZoneGate', gate_warp, name, 0, 'Native service front door')
            self.threshold(name, 1, 'SafariZoneGate', gate_warp, 'Second visible indoor exit mat')

    def ladder_sides(self):
        for name, index, dest, dest_index in (
            ('CliffCave_1F', 0, 'CliffCave_2F', 0),
            ('CliffCave_2F', 0, 'CliffCave_1F', 0),
            ('CliffObservatory_1F', 1, 'CliffObservatory_2F', 0),
            ('CliffObservatory_2F', 0, 'CliffObservatory_1F', 1),
        ):
            self.go(name)
            t = self.game['maps'][name]['warp_events'][index]
            ladder = t['x'], t['y']
            for start, button in self.free_sides(name, ladder):
                self.walk(start)
                self.tick(button, 180)
                assert self.current() == dest, (name, ladder, start, self.current(), self.pos())
                self.log('Actual ladder or staircase activated from accessible side',
                         origin=name, threshold=ladder, approach=start)
                self.walk_away(dest)
                self.threshold(dest, dest_index, name, index, 'Continued away from stair landing')

    def seams(self):
        for a, (ax, ay), b, (bx, by), _ in SEAMS:
            self.go(a)
            for i in range(3):
                left, right = (ax + i, ay), (bx + i, by)
                self.walk(left)
                def round_trip():
                    self.tick(UP)
                    assert (self.current(), self.pos()) == (b, right), (a, b, i)
                    self.walk((right[0], right[1] - 1))
                    self.walk(right)
                    self.tick(DOWN)
                    assert (self.current(), self.pos()) == (a, left), (b, a, i)
                    self.walk((left[0], left[1] + 1))
                if i == 1:
                    self.capture(f'{a}-{b}-trail-roundtrip', round_trip)
                else:
                    round_trip()
                self.log('Open seam lane walked in both directions and left on arrival',
                         lane=i + 1, maps=[a, b])

    def boundaries(self):
        for name, points in BLOCKS.items():
            self.go(name)
            for point in points:
                x, y = point
                w, _ = self.game['size'][name]
                assert self.game['raw'][name][y * w + x] & 0x0C00, (name, point)
                count = 0
                for start, button in self.free_sides(name, point):
                    if self.game['path'](name, start) is None:
                        continue
                    self.walk(start)
                    self.tick(button)
                    assert (self.current(), self.pos()) == (name, start), (name, point, start)
                    count += 1
                if count:
                    self.log('Solid tile resisted controller movement', obstacle=point,
                             accessible_sides=count)

    def display(self, name, events, group):
        for i, event in enumerate(events):
            point = event['x'], event['y']
            for start, button in self.free_sides(name, point):
                if self.game['path'](name, start) is not None:
                    break
            else:
                raise AssertionError((name, group, point, 'No reader position'))
            self.walk(start)
            self.frames(1, button)
            self.frames(20)
            assert self.pos() == start
            self.session['key'](1)
            self.frames(40)
            assert self.read('sLockFieldControls', 1), (name, point, event['script'])
            self.shot(f'{name}-{group}-{i}')
            self.session['close']()
            self.log('Native interaction opened and closed', type=group,
                     object=point, script=event['script'])

    def visit_and_interact(self):
        for name in OWNED:
            self.go(name)
            self.walk(self.session['clear_point'](name, SHOTS[name]))
            self.shot(name)
            record = self.game['maps'][name]
            if name not in ('SafariGateClinic', 'SafariGateMart'):
                self.display(name, record['object_events'], 'person')
            self.display(name, record['bg_events'], 'sign')

    def services(self):
        key = self.session['key']
        sb = self.session['sb']
        syms = self.session['syms']
        self.go('SafariGateClinic')
        self.walk((7, 4))
        assert self.game['behavior']('SafariGateClinic', 7, 3) == 0x80
        party = self.read('gPlayerPartyPtr')
        self.session['write'](party + 86, 1, 2)
        self.frames(1, UP)
        self.frames(20)
        key(1)
        self.frames(120)
        assert self.read('sLockFieldControls', 1)
        for _ in range(12):
            if not self.read('sLockFieldControls', 1):
                break
            key(1)
            self.frames(180)
        self.session['close']()
        assert self.read(party + 86, 2) == self.read(party + 88, 2) > 1
        assert (self.read(sb() + 0x1C, 1), self.read(sb() + 0x1D, 1)) == self.game['locations']['SafariZoneGate']
        assert (self.read(sb() + 0x20, 2), self.read(sb() + 0x22, 2)) == (6, 12)
        self.shot('SafariGateClinic-after-healing')
        self.log('Native clinic healed 1 HP private fixture and set Safari Gate respawn')

        self.go('SafariGateMart')
        self.walk((3, 3))
        assert self.game['behavior']('SafariGateMart', 2, 3) == 0x80
        self.frames(1, LEFT)
        self.frames(20)
        key(1)
        self.frames(120)

        def active(task):
            address = syms[task] | 1
            return any(self.read(syms['gTasks'] + index * 40) == address
                       and self.read(syms['gTasks'] + index * 40 + 4, 1)
                       for index in range(16))

        def purse():
            encryption = self.read(self.read('gSaveBlock2Ptr') + 0xAC)
            money = self.read(sb() + 0x490) ^ encryption
            count = sum(self.read(sb() + 0x562 + i * 4, 2) ^ (encryption & 0xFFFF)
                        for i in range(186) if self.read(sb() + 0x560 + i * 4, 2) == 1)
            return money, count

        for _ in range(3):
            if active('Task_ShopMenu'):
                break
            key(1)
            self.frames(180)
        assert active('Task_ShopMenu')
        cash, balls = purse()
        assert cash >= 200
        key(1)
        self.frames(300)
        assert active('Task_BuyMenu')
        key(1)
        self.frames(300)
        assert active('Task_BuyHowManyDialogueHandleInput')
        for _ in range(3):
            key(1)
            self.frames(300)
        assert purse() == (cash - 200, balls + 1)
        self.shot('SafariGateMart-native-purchase')
        for _ in range(8):
            key(2)
            self.frames(180)
        self.session['close']()
        self.log('Bought one Poke Ball from the native Safari Mart at the listed price')

        self.go('SafariGateClinic')
        self.walk((10, 2))
        assert self.game['behavior']('SafariGateClinic', 10, 1) == 0x83
        self.frames(1, UP)
        self.frames(20)
        key(1)
        self.frames(120)
        for _ in range(8):
            if active('Task_HandleMultichoiceInput'):
                break
            key(1)
            self.frames(90)
        assert active('Task_HandleMultichoiceInput')
        self.shot('SafariGateClinic-PC-menu')
        key(2)
        self.frames(240)
        self.session['close']()
        self.log('Native Safari clinic PC powers on and exits back to the floor')

    def surf(self):
        self.go('SafariWetlands')
        self.harness['dry_only'] = False
        self.harness['route_cache'].clear()
        land = (18, 18)
        water = (13, 16)
        self.walk(land)
        self.walk(water)
        assert self.read('gPlayerAvatar', 1) & 8 and self.pos() == water
        self.shot('SafariWetlands-Joe-surf')
        self.walk(land)
        assert not self.read('gPlayerAvatar', 1) & 8
        self.harness['dry_only'] = True
        self.harness['route_cache'].clear()
        self.log('Joe can enter the western pool with Surf and dismount at the boardwalk')

    def save_copies(self):
        for name in OWNED:
            self.go(name)
            target = self.session['clear_point'](name, SHOTS[name])
            self.walk(target)
            self.save(f'{name}-normal-save')
            assert not self.read('gPlayerAvatar', 1) & 8
            self.log('Normal battery-save Continue and walk-away', saved=target,
                     walked_to=self.walk_away(name))
        self.go('CianwoodCity')
        self.log('Returned to Cianwood from the Safari grounds using the actual routes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--revision', help='Full source revision when testing a frozen ROM tree')
    parser.add_argument('--local-start', action='store_true',
                        help='Start from an authentic Cianwood battery for the local circuit')
    opts = parser.parse_args()
    out = opts.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    source_digest = hashlib.sha256(opts.save.read_bytes()).hexdigest()
    battery = out / 'input-copy.sav'
    assert battery != opts.save.resolve()
    shutil.copyfile(opts.save, battery)
    session = load(battery, opts.library, out, opts.rom_sha256,
                   source_revision=opts.revision, local_start=opts.local_start)
    tour = Tour(session)
    setup = ('Copied old battery and cold Continue. Movement, doors, stairs, purchases and saves '
             'use native mGBA controller input. The actual survey dialogue enables RAM-only Surf. '
             'Only encounter suppression and the clinic 1 HP fixture write test RAM. No party '
             'grants or coordinate, warp or saved-progress setup.')
    try:
        tour.survey_coast()
        tour.doors()
        tour.ladder_sides()
        tour.seams()
        tour.boundaries()
        tour.visit_and_interact()
        tour.surf()
        tour.services()
        tour.save_copies()
    except Exception as error:
        session['shot']('failure')
        session['finish'](dict(controller_checks=tour.results, setup=setup), error=repr(error))
        raise
    finally:
        assert hashlib.sha256(opts.save.read_bytes()).hexdigest() == source_digest
    session['finish'](dict(controller_checks=tour.results, setup=setup))


if __name__ == '__main__':
    main()
