"""Check the installed Frontier gardens without calling the terrain writer."""
from validate_black_ledger_coast import adjacent, flood, tile_attributes, words
from validate_black_ledger_frontier import behavior, load

GATE = 'FrontierPierGate'
PARK = 'FrontierCourtGardens'
TOWER = 'FrontierBattleTower'
TOP = 'FrontierTowerCourt'

# Name, exterior entrance, width and height of solid facade, first door
# ordinal in the room, and coordinates of its two return leaves.
VENUES = (
    (GATE,                    (21, 24), (3, 3), 2, (7, 2)),
    ('FrontierBattleFactory', (9, 8),   (6, 3), 0, (9, 13)),
    ('FrontierBattleHall',    (33, 8),  (5, 3), 0, (10, 13)),
    ('FrontierBattleArcade',  (7, 20),  (3, 3), 0, (8, 14)),
    ('FrontierBattleCastle',  (32, 20), (3, 6), 0, (9, 15)),
    (TOWER,                   (20, 7),  (3, 5), 1, (8, 12)),
)
DRILLS = {
    'FrontierBattleFactory': (9, 8), 'FrontierBattleHall': (11, 3),
    'FrontierBattleArcade': (8, 7), 'FrontierBattleCastle': (10, 4), TOP: (10, 3),
}


def verify_courts():
    names = {PARK, TOP, *(v[0] for v in VENUES)}
    maps = {n: load(f'data/maps/{n}/map.json') for n in names}
    layouts = {l['id']:l for l in load('data/layouts/layouts.json')['layouts']}
    attrs = tile_attributes()
    points = {}
    for n, m in maps.items():
        l = layouts[m['layout']]
        w, h = l['width'], l['height']
        cells = words(l['blockdata_filepath'])
        pool = tuple(attrs[l[k]] for k in ('primary_tileset', 'secondary_tileset'))
        warps = {(e['x'], e['y']) for e in m['warp_events']}
        signs = {(e['x'], e['y']) for e in m['bg_events']}
        actors = {(e['x'], e['y']) for e in m['object_events']}
        assert len(warps) == len(m['warp_events'])
        assert actors and not (actors & signs or actors & warps or warps & signs)
        points[n] = values = {(i%w,i//w):v for i,v in enumerate(cells)}
        dry = {p for p,v in values.items() if v&0xfc00 == 0x3000} - actors - warps
        assert flood(min(dry),dry) == dry, (n, 'Disconnected walking area')
        for p in dry | actors:
            assert values[p]&0xfc00 == 0x3000 and behavior(pool,values[p]) == 0, (n,p)
        for p in signs:
            assert values[p]&0xc00, (n, 'Walkable sign', p)
        for p in signs | actors | warps:
            assert set(adjacent(*p)) & dry, (n, 'No approach', p)
        for (x,y),v in values.items():
            mb = behavior(pool,v)
            if v in (0x071F,0x06C6,0x06C7):
                # BG1 would hide Joe's head at the screen or planter.
                assert pool[1][v&511]>>12 == 1, (n,x,y,'Foreground over Joe')
            assert v not in (0x0719,0x0721), (n,x,y,'Foreground fixture')
            if (x,y) in warps:
                assert not v&0xc00 and mb in (0x60,0x61,0x65), (n,x,y)
                assert (x,y+(-1 if mb==0x65 else 1)) in dry, (n, 'Landing', x,y)
            else:
                assert mb not in range(0x60,0x6a), (n, 'Stray warp behavior', x,y)
                if n == PARK and v&1023 in (0xc6,0xc7):
                    assert v&0xc00, (n, 'Tree', x,y)
        if n in DRILLS:
            x,y = DRILLS[n]
            assert signs == {(x,y),(x+1,y)}
            assert [values[x+i,y] for i in (0,1)] == [0x6C6,0x6C7]
            assert all(e['script'] == n+'_Drill' for e in m['bg_events'])
    def check(n, index, xy, dest, back):
        assert maps[n]['warp_events'][index] == dict(
            x=xy[0],y=xy[1],elevation=0,dest_map=maps[dest]['id'],dest_warp_id=str(back)), (n,index)
    assert len(maps[PARK]['warp_events']) == 6
    for slot, (name, door, (width,height), index, (left,y)) in enumerate(VENUES):
        check(PARK,slot,door,name,index)
        for leaf in range(2):
            check(name,index+leaf,(left+leaf,y),PARK,slot)
            assert points[name][left+leaf,y] == (0x33FC if name==GATE else 0x208+leaf)
        x0 = door[0] - (width-2)
        for x in range(x0,x0+width):
            for row in range(door[1]-height+1,door[1]+1):
                tile = points[PARK][x,row]
                assert 0x396 <= tile&1023 <= 0x3E7 and bool(tile&0xc00) == ((x,row)!=door), (name,x,row)
    for leaf in range(2):
        assert maps[GATE]['warp_events'][leaf] == dict(x=7+leaf,y=11,elevation=0,
            dest_map='MAP_FRONTIER_PROMENADE',dest_warp_id='1')
        assert points[GATE][7+leaf,11] == 0x208+leaf
    check(TOWER,0,(14,3),TOP,0)
    check(TOP,0,(3,11),TOWER,0)
    print('Frontier pier gate, all five courts, guides, drills, full return mats and garden facade footprints PASS')
    return names


if __name__ == '__main__':
    verify_courts()
