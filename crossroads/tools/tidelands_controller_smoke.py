#!/usr/bin/env python3
"""Controller and save regressions for Cianwood, Cliff Cave and the crystal stairs."""
import argparse
import hashlib
from pathlib import Path
import shutil

from build_johto_tidelands import CAMERA, HARBOR, CITY, TOWER, ROUTE, CLIFF, OLD_CLIFF
from player_sprite_visibility import visible_pixels
from qa10_city_runtime import load
from safari_coast_controller_smoke import Tour, UP, DOWN, LEFT, RIGHT

VIEWS = {
    CAMERA: (6, 6), HARBOR: (7, 6), CLIFF: (14, 12),
    TOWER[0]: (11, 9), TOWER[1]: (11, 10), TOWER[2]: (11, 9),
}


class TidelandTour(Tour):
    def __init__(self, session):
        super().__init__(session)
        self.shot = self.settled_shot

    def settled_shot(self, label):
        # Let both lines finish printing before retaining review frames.
        if self.read('sLockFieldControls', 1) and label != 'camera-prompt':
            self.frames(205)
        return self.session['shot'](label)

    def visible(self, label):
        self.shot(label)
        pixels = visible_pixels(self.session['out'] / (label + '.png'),
                                self.session['syms'], self.read)
        assert pixels[0] == pixels[1], (label, self.pos(), pixels)
        self.log('Joe fully visible', frame=label, opaque_pixels=pixels[0])

    def blocked(self, label, obstacles):
        name = self.current()
        for x, y in obstacles:
            assert self.game['raw'][name][y*self.game['size'][name][0]+x] & 0xc00
            trials = []
            for side, key in self.free_sides(name, (x, y)):
                self.walk(side)
                self.tick(key, 28)
                assert (self.current(), self.pos()) == (name, side), (name, side, x, y)
                if label == 'Hedges' and key == UP:
                    self.visible(f'hedge-{x}-{y}')
                trials.append(side)
            assert trials, (name, x, y, 'No accessible side')
            self.log(label, obstacle=(x,y), stopped_at=trials)

    def courtyard(self):
        self.walk((11,13))
        def walk_to_edge():
            self.tick(DOWN, 30)
            assert self.pos() == (11,14)
            self.tick(DOWN, 30)
            assert self.pos() == (11,14)
            self.shot('behind-gym')
            visible, total = visible_pixels(self.session['out'] / 'behind-gym.png',
                                            self.session['syms'], self.read)
            assert visible * 2 > total, ('Joe obscured', visible, total)
            self.log('Visible behind Gym eave', opaque_pixels=total, visible=visible)
            self.tick(UP, 30)
            assert self.pos() == (11,13)
        self.capture('behind-gym', walk_to_edge)
        self.blocked('Gym rear and flanks', [(x,15) for x in range(9,15)]+[(8,16),(15,16)])
        for x,y in ((6,11),(16,12),(33,33)):
            self.blocked('Hedges', [(x+dx,y+dy) for dx in (0,1) for dy in (0,1)])
        for i in (2,7):
            self.threshold(CITY, i, 'CianwoodCity_Gym', int(i==7), 'Gym front')
            self.threshold('CianwoodCity_Gym', int(i==7), CITY, i, 'Gym return')

    def room(self, name):
        assert self.current() == name
        self.walk(VIEWS[name])
        self.visible(name)
        data = self.game['maps'][name]
        if name != CAMERA:
            self.display(name, data['object_events'], 'person')
        self.display(name, data['bg_events'], 'read')

    def photo(self, yes):
        self.walk((7,6))
        self.frames(1, UP)
        self.frames(25)
        press = self.session['key']
        syms = self.session['syms']
        press(1)
        for _ in range(36):
            self.frames(10)
            if any(self.read(syms['gTasks'] + i*40) == syms['Task_HandleYesNoInput'] | 1
                   and self.read(syms['gTasks'] + i*40+4, 1) for i in range(16)):
                break
        else:
            raise AssertionError('Missing native Yes/No menu')
        self.shot('camera-prompt')
        press(1 if yes else 2)
        self.frames(160)
        assert self.read('gSpecialVar_Result',2) == int(yes)
        assert self.read('sLockFieldControls',1)
        self.shot('photo-yes' if yes else 'photo-no')
        self.session['close']()
        self.walk((6,6))
        self.log('Portrait dialogue', agreed=yes)

    def houses(self):
        # Original ca4f6cef made all four upper rows walkable beneath the roofs.
        for i,x,y,left in ((3,10,28,8),(5,25,34,24),(4,30,13,28),(2,10,5,8)):
            self.walk((x,y-1))
            self.tick(DOWN, 28)
            assert self.pos() == (x,y-1)
            self.visible(f'roof-{i}')
            self.blocked('Rear roof line', [(xx,y) for xx in range(left,left+4)])
        for i, name, x, y, w in ((8,CAMERA,17,8,5),(9,HARBOR,33,30,4)):
            self.blocked('Rear roof line', [(xx,y-3) for xx in range(x-1,x+w-1)])
            # The local resident at 31,29 occupies the only approach to 32,29.
            walls = [(xx,yy) for xx in (x+w-2,x-1) for yy in (y-2,y-1)
                     if (xx,yy) != (32,29)]
            walls += [(xx,y) for xx in range(x-1,x+w-1) if xx != x]
            self.blocked('House flanks', walls)
            self.display(CITY, [self.game['maps'][CITY]['bg_events'][i-8+9]], name+'-sign')
            self.walk((x,y+1))
            self.visible('street-'+name)
            for leaf in (0,1):
                # Approach from each side of the doorstep before turning in.
                self.walk((x-1+leaf*2,y+1))
                self.threshold(CITY, i, name, 0, 'Entered from lateral pavement')
                if leaf == 0:
                    self.room(name)
                    if name == CAMERA:
                        self.photo(False)
                        self.capture('portrait', lambda: self.photo(True))
                        self.blocked('Print cabinet and desk', [(2,2),(10,8)])
                    else:
                        self.blocked('Beds and table', [(2,4),(8,7)])
                self.walk((5 if leaf == 0 else 8,10))
                self.threshold(name, leaf, CITY, i, 'Full exit mat')
                self.visible(name+f'-return-{leaf}')

    def cliff_rooms(self):
        self.game['warp'](6)
        self.game['warp'](1)
        assert self.current() == ROUTE
        self.display(ROUTE, self.game['maps'][ROUTE]['bg_events'][-2:], 'cliff-post')
        self.blocked('Rock beside new openings', [(14,9),(17,9),(34,10)])
        for i,x,y,name in ((4,16,9,TOWER[0]), (5,33,10,CLIFF)):
            self.walk((x,y+1))
            self.visible('path-'+name)
            self.walk((x+1,y+1))
            self.threshold(ROUTE, i, name, 0, 'Into the cliff from the east')
            self.room(name)
            if i == 4:
                self.blocked('Blue crystal', [(11,5)])
                self.walk((11,13))
                self.capture('crystal-pools', lambda: self.walk((11,6)))
                self.threshold(name, 1, TOWER[1], 0, 'Middle room')
                self.room(TOWER[1])
                self.blocked('Red crystals', [(11,9),(7,6)])
                self.threshold(TOWER[1], 1, TOWER[2], 0, 'Chamber')
                self.room(TOWER[2])
                self.blocked('Tone stones', [(8,9),(11,6),(14,9)])
                self.threshold(TOWER[2], 0, TOWER[1], 1, 'Return downstairs')
                self.threshold(TOWER[1], 0, name, 1, 'Return to pools')
            else:
                self.blocked('Rock at pool', [(11,11)])
                self.threshold(name, 1, OLD_CLIFF, 2, 'Older cliff chamber')
                self.threshold(OLD_CLIFF, 2, name, 1, 'Back to high gallery')
            self.threshold(name, 0, ROUTE, i, 'Cliff exit')
            self.walk((x-1,y+2))
            self.walk((x,y+2))
            self.threshold(ROUTE, i, name, 0, 'Into the cliff from the west')
            self.threshold(name, 0, ROUTE, i, 'Cliff exit')
        self.game['warp'](0)
        self.game['warp'](0)
        assert self.current() == CITY

    def ladder_approaches(self):
        for start, index, end, back in ((TOWER[0],1,TOWER[1],0),
                                        (TOWER[1],1,TOWER[2],0), (CLIFF,1,OLD_CLIFF,2)):
            self.go(start)
            doorway = self.game['maps'][start]['warp_events'][index]
            other = self.game['maps'][end]['warp_events'][back]
            x,y = doorway['x'],doorway['y']
            u,v = other['x'],other['y']
            for dx,dy,key in ((0,1,UP),(0,-1,DOWN),(1,0,LEFT),(-1,0,RIGHT)):
                for a,b,target,arrival in ((x,y,end,(u,v)),(u,v,start,(x,y))):
                    self.walk((a+dx,b+dy))
                    self.tick(key,180)
                    assert (self.current(),self.pos()) == (target,arrival)
                    self.log('Ladder approach', origin=(a+dx,b+dy), departure=(a,b),
                             facing=self.session['facing'](), walk_away=self.walk_away(target))

    def save_cycle(self):
        for name, point in VIEWS.items():
            self.go(name)
            self.walk(point)
            self.save(name+'-save')
            self.log('Native Save and cold Continue', left_for=self.walk_away(name))
        self.go(CITY)

    def pools(self):
        self.survey_coast()
        for area, home, water, away, label in (
            (TOWER[0], (9, 9), (7, 9), (5, 9), 'west-pool'),
            (TOWER[0], (13, 9), (15, 9), (17, 9), 'east-pool'),
            (CLIFF, (13, 7), (13, 8), (13, 10), 'gallery-pool'),
        ):
            self.go(area)
            self.walk(home)
            self.harness['dry_only'] = False
            self.harness['route_cache'].clear()
            self.walk(water)
            assert self.pos() == water and self.read('gPlayerAvatar', 1) & 8
            self.shot(label)
            self.walk(away)
            assert self.pos() == away and not self.read('gPlayerAvatar', 1) & 8
            self.harness['dry_only'] = True
            self.harness['route_cache'].clear()
            self.log('Used survey Surf and dismounted on far shore', start=home, pool=water)
        self.go(CITY)
        self.survey_desk_off()

    def survey_desk_off(self):
        self.go('CianwoodCity_PokemonCenter_1F')
        self.walk((2, 4))
        self.frames(1, UP)
        self.frames(20)
        self.session['key'](1)
        self.frames(180)
        self.session['close']()
        assert not self.read('sJohtoTestAccess', 1)
        self.log('Survey desk off')

    def legacy(self, old):
        assert self.current() == CITY and self.pos() != old
        assert self.dry(CITY, self.pos()) and self.pos() not in self.game['active_warps'](CITY)
        self.visible('safe-landing')
        self.log('Continue after new construction', prior=old, landing=self.pos(),
                 left_for=self.walk_away(CITY))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--rom-sha256', required=True)
    parser.add_argument('--revision')
    parser.add_argument('--case', choices=('houses','courtyard','cliffs','ladders','saves','pools','camera-old','harbor-old','roof-old'), required=True)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    copy = options.output.resolve()/'input-copy.sav'
    assert options.save.resolve() != copy
    before = hashlib.sha256(options.save.read_bytes()).hexdigest()
    shutil.copyfile(options.save,copy)
    session = load(copy, options.library, options.output.resolve(), options.rom_sha256,
                   source_revision=options.revision, local_start=True)
    tests = TidelandTour(session)
    try:
        if options.case.endswith('-old'):
            tests.legacy({'camera-old': (17,7), 'harbor-old': (34,28), 'roof-old': (10,5)}[options.case])
        else:
            if tests.current() == 'CianwoodPharmacy':
                tests.game['warp'](0)
            assert tests.current() == CITY
            actions = dict(houses=tests.houses, courtyard=tests.courtyard, cliffs=tests.cliff_rooms,
                           ladders=tests.ladder_approaches, saves=tests.save_cycle, pools=tests.pools)
            actions[options.case]()
            tests.go(CITY)
        assert hashlib.sha256(options.save.read_bytes()).hexdigest() == before
        session['finish'](dict(case=options.case, results=tests.results, passed=True))
    except Exception as error:
        session['finish'](dict(case=options.case, results=tests.results, passed=False), error=str(error))
        raise


if __name__ == '__main__':
    main()
