"""Original Black Ledger highland maps and public service rooms."""
from collections import deque
from functools import lru_cache
import json
from pathlib import Path
import struct
import subprocess

from hgss_ecruteak_family import FOOTHILL_FACE, FOOTHILL_TRAIL

ROOT = Path(__file__).resolve().parents[2]
BASE = "189325b4ed2b00ce86f36b7bf2413ad5faf32459"
TOWN = "MahoganyTown"
LAKE = "LakeOfRage"
ROAD = "JohtoRoute42"
RIDGE = "JohtoRoute43"
RANGER = "LakeOfRage_RangerHut"
YARD = "MahoganyTown_SupplyOffice"
CENTER = "MahoganyTown_PokemonCenter_1F"
MART = "MahoganyTown_Mart"
RESIDENCE = "MahoganyTown_Residence"
WORKSHOP = "MahoganyTown_Workshop"
LAKE_LAYOUT = "LAYOUT_BL_LAKE_OF_RAGE"
TOWN_LAYOUT = "LAYOUT_BL_MAHOGANY_TOWN"
MORTAR = tuple(f"MtMortar_{i}F" for i in range(1, 5))
NEW = ((RANGER, LAKE), (YARD, TOWN))
OWNED = (TOWN, LAKE, ROAD, RIDGE, CENTER, MART, RESIDENCE, WORKSHOP, *MORTAR, RANGER, YARD)

GRASS = 0x3001
TALL_GRASS = 0x300D
GROUND = 0x3129
TRAIL = 0x3202
DECK = 0x31B3
WATER = 0x1170
STONE = 0x4c6
PINE = ((0x5D4, 0x5D5), (0x5DC, 0x5DD), (0x7E8, 0x7E9))
FLOOR = 0x3220
DISUSED_FLOOR_IDS = (0x223, 0x224)

ROOM_SITE = {
    RANGER: (38, 33, "LAYOUT_BL_LAKE_RANGER_HUT", "MAP_LAKE_OF_RAGE_RANGER_HUT"),
    YARD: (38, 26, "LAYOUT_BL_MAHOGANY_SUPPLY_OFFICE", "MAP_MAHOGANY_TOWN_SUPPLY_OFFICE"),
}


@lru_cache(maxsize=None)
def source(path):
    return subprocess.check_output(["git", "show", BASE + ":" + path], cwd=ROOT)


def fields(name):
    return json.loads(source(f"data/maps/{name}/map.json"))


def read_words(data):
    return struct.unpack(f"<{len(data) // 2}H", data)


def write_words(data):
    return struct.pack(f"<{len(data)}H", *data)


class Plan:
    def __init__(self, w, h, data):
        self.w, self.h, self.data = w, h, list(data)

    def get(self, x, y):
        return self.data[y * self.w + x]

    def put(self, x, y, value):
        assert 0 <= x < self.w and 0 <= y < self.h, (x, y, self.w, self.h)
        self.data[y * self.w + x] = value

    def fill(self, x, y, w, h, value):
        for row in range(y, y + h):
            for col in range(x, x + w):
                self.put(col, row, value)

    def stamp(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, value in enumerate(row):
                self.put(x + dx, y + dy, value)

    def path(self, width, points, value=TRAIL):
        for (a, b), (x, y) in zip(points, points[1:]):
            assert a == x or b == y, ((a, b), (x, y))
            self.fill(min(a, x), min(b, y), abs(a - x) + width, abs(b - y) + width, value)

    def trees(self, clusters):
        for x, y in clusters:
            self.stamp(x, y, PINE)

    def restore(self, baseline, xs, ys):
        for y in ys:
            for x in xs:
                self.put(x, y, baseline[y * self.w + x])


def original(name, by_layout):
    m = fields(name)
    l = by_layout[m["layout"]]
    return m, l, Plan(l["width"], l["height"], read_words(source(l["blockdata_filepath"])))


def warp(x, y, dest, index):
    return dict(x=x, y=y, elevation=0, dest_map=dest, dest_warp_id=str(index))


def sign(x, y, script):
    return dict(type="sign", x=x, y=y, elevation=0, player_facing_dir="BG_EVENT_PLAYER_FACING_ANY", script=script)


def room_actor(x, y, graphics, script):
    return dict(graphics_id="OBJ_EVENT_GFX_" + graphics, x=x, y=y, elevation=3,
                movement_type="MOVEMENT_TYPE_FACE_DOWN", movement_range_x=0, movement_range_y=0,
                trainer_type="TRAINER_TYPE_NONE", trainer_sight_or_berry_tree_id="0", script=script, flag="0")


def pin_anchors(m, p, base):
    for e in m["warp_events"] + m["bg_events"] + m["coord_events"] + m["object_events"]:
        x, y = e["x"], e["y"]
        p.put(x, y, base[y * p.w + x])


def town(plan, header):
    p = plan
    # These plots link the existing clinic, workshop and Gym to the original
    # west/east road, without moving a facade, sign or heal destination.
    p.fill(15, 24, 17, 18, GRASS)
    p.path(2, ((19, 22), (19, 35), (33, 35), (33, 33)))
    p.path(2, ((11, 35), (19, 35), (19, 38), (34, 38)))
    p.fill(29,36,11,4,0x3202)
    p.trees(((16,31),(22,28),(27,31),(27,37),(29,25),(41,39),(17,39)))
    p.fill(24,24,4,2,GROUND)
    for x,y in ((24,24),(25,25),(28,28),(31,27),(25,40),(31,31)):
        p.put(x,y,0x3004)
    p.stamp(22,24,((0x0406,0x0407),))
    p.fill(16,26,2,1,0x3004)
    p.stamp(32,37,((0x0406,0x0407),))
    p.stamp(36,37,((0x0406,0x0407),))
    # Restore whole roadside pines after paving. Retire the stray stairs
    # that were a remnant of the old test map east of the workshop.
    p.fill(39,16,3,2,GRASS)
    p.trees(((39,16),(40,36)))
    # The rear fascia draws above Joe on these inherited shop and home roofs.
    # Retain their exact graphics and mark all sixteen cells impassable.
    for left,y in ((33,29),(20,7),(7,7),(34,7)):
        for x in range(left,left+4):
            p.put(x,y,(p.get(x,y)&0x3FF)|0x400)
    p.fill(37,25,6,7,GROUND)
    p.path(2, ((43,22),(43,30),(41,30)), TRAIL)
    p.fill(42,32,2,1,GRASS)
    # The mountain tileset on Route 44 has a different secondary road at
    # 0x202 and no pine bases at 0x3E8/9. Use common primary terrain across
    # the scroll margin. Keep every passability bit and the office footprint.
    for y in range(8,36):
        for x in range(40,48):
            if p.get(x,y)==TRAIL:
                p.put(x,y,GROUND)
    for x,y in ((42,6),(46,4),(46,10),(46,16),(46,28),(46,34)):
        p.fill(x,y,2,3,STONE)


def foothills(plan, header):
    p = plan
    # Untouched western camera columns, custom gate approaches and eastern
    # join. In between, the three dated trailheads stand on a ridge terrace.
    for y in range(2, 26):
        for x in range(7, 57):
            p.put(x, y, GRASS)
    p.path(3, ((6, 13), (19, 13), (19, 17), (46, 17), (46, 13), (58, 13)))
    p.path(2, ((10, 7), (10, 13), (20, 13)))
    p.path(2, ((31, 7), (31, 17)))
    p.path(2, ((51, 7), (51, 13)))
    p.path(2, ((16, 16), (16, 22), (39, 22), (39, 17)), 0x3000 | FOOTHILL_TRAIL)
    p.path(2, ((36, 12), (43, 12), (43, 16)), 0x3000 | FOOTHILL_TRAIL)
    for x,y,length in ((8,2,10),(20,2,9),(33,2,9),(45,2,10)):
        p.fill(x,y,length,1,0x0471)
        p.fill(x,y+1,length,1,0x0400 | FOOTHILL_FACE)
        p.put(x,y+1,0x0478)
        p.put(x+length-1,y+1,0x047D)
    for x, y, w, h in ((12, 18, 7, 3), (24, 22, 5, 3), (45, 21, 9, 3), (21, 9, 6, 3), (37, 5, 8, 3)):
        p.fill(x, y, w, h, TALL_GRASS)
    for x,y in ((12,5),(16,5),(21,4),(24,5),(34,5),(40,5),(45,5),(54,5),(52,22),
                (45,23),(41,21),(32,22),(27,22),(22,23),(13,21),(8,22),(54,16),(34,10)):
        p.trees(((x,y),))
    # Old mouths preserve their graphics/threshold behavior exactly, including
    # the rock cap and approach apron at all three physical entries.
    base = read_words(source("data/layouts/JohtoRoute42/map.bin"))
    for x in (10, 31, 51):
        p.restore(base, range(x - 1, x + 2), range(4, 9))
    for x,y in ((21,20),(37,19),(25,13),(24,15),(9,19),(40,9),(51,16),(44,20)):
        p.put(x,y,0x3004)


def ridge(plan, header):
    p = plan
    p.fill(2, 7, 24, 26, GRASS)
    p.path(3, ((13, 4), (13, 8), (19, 8), (19, 18), (10, 18), (10, 26), (13, 26), (13, 35)))
    p.path(2, ((13, 9), (8, 9), (8, 16), (10, 16), (10, 19)), GROUND)
    p.path(2, ((20, 17), (23, 17), (23, 25), (15, 25), (15, 28)), GROUND)
    for x,y,w,h in ((3,8,4,6),(12,12,5,4),(4,23,5,6),(16,27,8,4),(22,11,3,3)):
        p.fill(x,y,w,h,TALL_GRASS)
    for x,y in ((2,7),(2,13),(3,19),(2,26),(5,31),(21,30),(23,27),(24,22),
                (23,14),(24,7),(11,11),(14,10),(12,20),(16,20),(5,15),(8,22)):
        p.trees(((x,y),))
    for x,y in ((7,13),(7,20),(17,15),(15,22),(23,12),(18,31)):
        p.put(x,y,0x3004)


def lake(plan, header):
    p = plan
    p.fill(2, 2, 44, 39, GRASS)
    # A broad shallow-edged lake bends around a central island. The southern
    # coast has two independent ferry piers and a land-only walk to the hut.
    water = {
        6: (16, 29), 7: (13, 33), 8: (11, 35), 9: (9, 37),
        10: (9, 38), 11: (8, 39), 12: (7, 39), 13: (7, 40),
        14: (6, 40), 15: (6, 40), 16: (6, 41), 17: (6, 41),
        18: (7, 41), 19: (7, 42), 20: (7, 42), 21: (7, 42),
        22: (8, 42), 23: (9, 41), 24: (10, 41), 25: (10, 41),
        26: (11, 40), 27: (11, 39), 28: (12, 39), 29: (13, 37),
        30: (14, 35), 31: (17, 32),
    }
    for y, (left, right) in water.items():
        p.fill(left, y, right - left + 1, 1, WATER)
    for y,left,right in ((15,21,24),(16,20,25),(17,19,26),(18,19,26),(19,19,27),(20,20,27),(21,21,26),(22,22,25)):
        p.fill(left,y,right-left+1,1,GROUND)
    p.trees(((22,17),))
    p.path(2, ((10,36),(23,36),(23,42)), GROUND)
    p.path(2, ((23,37),(39,37),(39,35)), GROUND)
    p.path(2, ((10,36),(5,36),(5,7),(17,7),(17,5),(31,5),(31,6),(41,6),(41,8),(44,8),(44,37),(39,37)), GROUND)
    p.trees(((2,2),(5,3),(9,4),(12,4),(33,2),(38,3),(42,3),(46,5),(43,14),(44,20),
             (44,28),(45,35),(4,11),(3,16),(3,22),(4,28),(2,35),(7,37),(13,38),(28,39),(33,38),(41,37)))
    p.fill(23,41,3,3,TRAIL)
    p.put(16,6,GROUND)
    # Both landmarks retain historical coordinates for old battery saves.
    # Two public jetties extend to the observation board and fishing guide.
    p.fill(20,25,3,10,DECK)
    p.fill(26,25,3,10,DECK)
    p.put(21,25,0x0403)


CAVERN_VOID = 0x0645
CAVERN_CHAMBERS = (
    ((2,3,8,4),(11,4,7,5),(19,3,7,6),(4,9,8,4),(4,16,10,4),(16,13,10,5)),
    ((2,3,8,6),(10,6,8,6),(19,3,7,4),(2,13,7,6),(10,16,8,4),(20,12,6,7)),
    ((2,3,9,4),(11,4,6,5),(20,3,6,4),(2,14,7,5),(10,13,8,6),(20,14,6,4)),
    ((2,3,8,5),(12,3,8,6),(21,6,5,5),(2,13,8,6),(13,12,8,7),(18,16,8,4)),
)
CAVERN_LINKS = (
    (((4,6),(4,9),(18,9),(18,6),(22,6)),((8,12),(8,16),(20,16)),((18,9),(18,16)),((13,6),(13,10))),
    (((5,8),(5,16),(14,16),(14,18)),((7,7),(15,7),(15,6),(22,6)),((17,9),(22,9),(22,16)),((10,11),(10,16),(17,16))),
    (((6,6),(6,17),(14,17),(14,13),(22,13),(22,6)),((11,7),(15,7),(15,14)),((18,16),(22,16))),
    (((6,7),(6,16),(19,16),(19,18)),((8,6),(15,6),(15,12),(22,12),(22,9)),((12,16),(12,12),(18,12))),
)
CAVERN_ROCKS = (
    ((13,8),(11,11),(23,7),(15,17),(20,14),(6,12)),
    ((7,7),(20,5),(11,8),(23,13),(17,18),(3,15)),
    ((8,5),(13,6),(21,5),(3,17),(16,16),(24,15)),
    ((7,5),(15,8),(23,9),(7,17),(14,15),(22,17)),
)
CAVERN_POOLS = (
    ((17,13,4,2), (20,9,4,2)),
    ((10,9,4,2),(20,14,4,2)),
    ((11,13,5,2),(7,7,4,2)),
    ((13,12,5,2),(16,4,3,3)),
)


def cave(p, header, floor):
    base = p.data[:]
    p.data = [CAVERN_VOID] * (p.w * p.h)
    for x,y,w,h in CAVERN_CHAMBERS[floor]:
        p.fill(x,y,w,h,0x3201)
    for path in CAVERN_LINKS[floor]:
        p.path(2,path,0x3201)
    for x,y,w,h in CAVERN_POOLS[floor]:
        p.fill(x,y,w,h,WATER)
    for x,y in CAVERN_ROCKS[floor]:
        p.put(x,y,0x0602)
    for e in header["warp_events"] + header["object_events"]:
        x,y=e["x"],e["y"]
        for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<a<p.w-1 and 0<b<p.h-1 and (y!=19 or b!=20):
                p.put(a,b,0x3201)
        p.put(x,y,base[y*p.w+x])
    # The far north sign stays readable. Place short limestone faces only
    # where a solid cell adjoins public cave floor above or below.
    note=header["bg_events"][0]
    x,y=note["x"],note["y"]
    p.put(x,y,0x0611)
    p.path(1,((x, y+1),(x,6),(22,6)),0x3201)
    plane=p.data[:]
    for y in range(1,p.h-1):
        for x in range(1,p.w-1):
            if plane[y*p.w+x]!=CAVERN_VOID:
                continue
            n=plane[(y-1)*p.w+x]
            s=plane[(y+1)*p.w+x]
            if s!=CAVERN_VOID and not s&0xC00:
                p.put(x,y,0x0622)
            elif n!=CAVERN_VOID and not n&0xC00:
                p.put(x,y,0x0611)
            elif any(v!=CAVERN_VOID and not v&0xC00 for v in (plane[y*p.w+x-1],plane[y*p.w+x+1])):
                p.put(x,y,0x0610)


def residence(p, header):
    base = p.data[:]
    # Rear kitchen, a family table and a tucked bedroom are visibly separate.
    p.stamp(2, 0, ((0x0779, 0x077A), (0x0781, 0x0782), (0x3389, 0x338A)))
    p.stamp(6, 0, ((0x0738, 0x0738), (0x0756, 0x0757), (0x335E, 0x335F)))
    p.stamp(11, 0, ((0x0779, 0x077A), (0x0781, 0x0782), (0x3389, 0x338A)))
    p.stamp(5, 4, ((0x376A, 0x376B), (0x3772, 0x3773)))
    p.stamp(2, 7, ((0x0766, 0x0767), (0x076E, 0x076F), (0x3376, 0x3377)))
    p.stamp(10, 8, ((0x0779, 0x077A), (0x0781, 0x0782), (0x3389, 0x338A)))
    pin_anchors(header,p,base)
    # Keep the readable shelf event on a complete plinth. Remove dangling
    # fragments of the old three-part table and the isolated corner tile.
    p.fill(2,3,3,1,FLOOR)
    p.put(10,3,FLOOR)
    p.put(11,2,0x0789)
    p.put(4,4,0x062B)
    p.put(7,4,0x062C)


def service(plan, center):
    # Existing native service scripts and counter interaction tiles are
    # untouched. Give both shared stock rooms their own small layout.
    if center:
        plan.stamp(10, 2, ((0x0616, 0x0617), (0x061E, 0x061F)))
        plan.put(3, 6, 0x0631)
    else:
        plan.stamp(8, 2, ((0x063B, 0x063C), (0x0643, 0x0644)))
        plan.put(7, 5, 0x3225)


def facility(name, parent, parent_index, layout, map_id):
    w,h=13,11
    p=Plan(w,h,[FLOOR]*(w*h))
    p.fill(0,0,w,1,0x0605)
    p.fill(0,1,w,1,0x060D)
    p.fill(0,2,1,h-2,0x0601)
    p.fill(w-1,2,1,h-2,0x0601)
    p.fill(0,h-1,w,1,0x0601)
    p.put(6,h-1,0x3209)
    if name==RANGER:
        actors=[room_actor(3,4,"HIKER","BlLakeRanger_TrailKeeper"),
                room_actor(10,6,"FISHERMAN","BlLakeRanger_BoatKeeper")]
        signs=[sign(11,2,"BlLakeRanger_TrailLog")]
        p.stamp(1,0,((0x0779,0x077A),(0x0781,0x0782),(0x3389,0x338A)))
        p.stamp(5,4,((0x376A,0x376B),(0x3772,0x3773)))
        p.stamp(9,0,((0x0738,0x0738),(0x0756,0x0757),(0x335E,0x335F)))
        p.stamp(2,7,((0x0766,0x0767),(0x076E,0x076F),(0x3376,0x3377)))
        p.put(11,2,0x0680)
    else:
        actors=[room_actor(3,5,"EXPERT_M","BlSupplyOffice_Clerk"),
                room_actor(10,4,"MAN_3","BlSupplyOffice_Inspector")]
        signs=[sign(4,2,"BlSupplyOffice_Inventory")]
        p.stamp(3,0,((0x0779,0x077A),(0x0781,0x0782),(0x3389,0x338A)))
        p.stamp(7,0,((0x0779,0x077A),(0x0781,0x0782),(0x3389,0x338A)))
        p.stamp(7,4,((0x376A,0x376B),(0x3772,0x3773)))
        p.stamp(9,7,((0x0766,0x0767),(0x076E,0x076F),(0x3376,0x3377)))
        p.put(4,2,0x078A)
    path=f"data/layouts/{name}"
    l=dict(id=layout,name=name+"_Layout",width=w,height=h,border_width=2,border_height=2,
           primary_tileset="gTileset_Building",secondary_tileset="gTileset_WesternInteriors",
           border_filepath=path+"/border.bin",blockdata_filepath=path+"/map.bin",layout_version="emerald")
    m=dict(id=map_id,name=name,layout=l["id"],music="MUS_LILYCOVE",region="REGION_HOENN",
           region_map_section=parent["region_map_section"],requires_flash=False,weather="WEATHER_NONE",
           map_type="MAP_TYPE_INDOOR",allow_running=True,allow_cycling=False,allow_escaping=False,
           show_map_name=False,battle_scene="MAP_BATTLE_SCENE_NORMAL",connections=None,
           object_events=actors,warp_events=[warp(6,10,parent["id"],parent_index)],coord_events=[],bg_events=signs)
    return m,l,p


def append_facility(m, p, name):
    x,y,_,map_id=ROOM_SITE[name]
    if name==RANGER:
        pieces=list(range(991,1000));w,h,leaf=3,3,1
    else:
        pieces=list(range(967,979));w,h,leaf=4,3,2
    for i,t in enumerate(pieces):
        xx,yy=i%w,i//w
        p.put(x+xx,y+yy,t|(0x3000 if (xx,yy)==(leaf,h-1) else 0x400))
    p.fill(x,y+h,w,2,GROUND)
    board=sign(x,y+h,"BlLakeRanger_HutSign" if name==RANGER else "BlSupplyOffice_Sign")
    p.put(board["x"],board["y"],0x0403)
    m["bg_events"].append(board)
    m["warp_events"].append(warp(x+leaf,y+h-1,map_id,0))


def lake_continue_mask(p, header):
    occupied = {(e["x"],e["y"]) for e in header["object_events"] + header["warp_events"]}
    dry = {(i%p.w,i//p.w) for i,c in enumerate(p.data) if c>>12==3 and not c&0xC00}
    start = (24,42)
    assert start in dry
    seen = {start}
    queue = deque(seen)
    while queue:
        x,y=queue.popleft()
        for dest in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if dest in dry and dest not in occupied and dest not in seen:
                seen.add(dest)
                queue.append(dest)
    assert dry-occupied-seen # Deliberate island reached by Surf.
    return bytes(2 if c>>12==1 and not c&0xC00 else 5 if (i%p.w,i//p.w) in seen
                 else 1 if (i%p.w,i//p.w) in dry-occupied else 0 for i,c in enumerate(p.data))


def append_layout(l, layouts, by_layout, write, border):
    if l["id"] not in by_layout:
        layouts.append(l)
        by_layout[l["id"]]=l
    assert by_layout[l["id"]]==l
    write(l["border_filepath"],border)


DIALOGUE = (
    ("BlLakeRanger_HutSign","Lake Watch. Trail register and pier conditions.","SIGN"),
    ("BlLakeRanger_TrailKeeper","Follow the west bank to the lookout. The island has a beach on its south shore.","NPC"),
    ("BlLakeRanger_BoatKeeper","Both jetties lead back to the shore. Leave the north rocks clear for fishing.","NPC"),
    ("BlLakeRanger_TrailLog","Today's log lists both jetties open. Fog tends to settle near the island by dusk.","SIGN"),
    ("BlSupplyOffice_Sign","Trail supply office. Public equipment inspection.","SIGN"),
    ("BlSupplyOffice_Clerk","The workshop handles repairs. I keep a list of tools and blankets for the trail crew.","NPC"),
    ("BlSupplyOffice_Inspector","The rope on this table is drying. Wet rope goes on the lower rack.","NPC"),
    ("BlSupplyOffice_Inventory","Thick ropes, oilcloth, spare lanterns and nails. Every return goes in the ledger.","SIGN"),
    ("BlMortar_1Guide","The west opening leads down to Route 42. Follow the upper passage to reach the middle trailhead.","NPC"),
    ("BlMortar_2Guide","These shallow pools collect water from the ridge. Both ladders have a dry approach.","NPC"),
    ("BlMortar_3Guide","Use the southern chamber to get around the pools. The northeast ladder reaches the upper landing.","NPC"),
    ("BlMortar_4Guide","The east trailhead is through the lower opening. The western ladder returns to the deeper rooms.","NPC"),
    ("BlMortar_1Note","West trailhead. Northeast to the middle gallery.","SIGN"),
    ("BlMortar_2Note","Upper ladder to the central gallery. Lower exits to the west gallery and middle trailhead.","SIGN"),
    ("BlMortar_3Note","Southwest returns to the middle gallery. Northeast to the eastern landing.","SIGN"),
    ("BlMortar_4Note","Eastern landing. Follow the lower path out to Route 42.","SIGN"),
)


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(n in maps for n in (TOWN, ROAD, RIDGE, LAKE, *MORTAR)):
        return {}
    for name in OWNED:
        if name in (RANGER,YARD):
            continue
        m,l,p=original(name,by_layout)
        base=p.data[:]
        if name==TOWN:
            town(p,m)
            if YARD in maps:
                append_facility(m,p,YARD)
            historical=l
            folder="data/layouts/BlackLedgerMahoganyTown"
            l=dict(historical,id=TOWN_LAYOUT,name="BlackLedgerMahoganyTown_Layout",
                   blockdata_filepath=folder+"/map.bin",border_filepath=folder+"/border.bin")
            m["layout"]=TOWN_LAYOUT
            append_layout(l,layouts,by_layout,write,source(historical["border_filepath"]))
        elif name==LAKE:
            lake(p,m)
            if RANGER in maps:
                append_facility(m,p,RANGER)
            historical=l
            folder="data/layouts/BlackLedgerLakeOfRage"
            l=dict(historical,id=LAKE_LAYOUT,name="BlackLedgerLakeOfRage_Layout",
                   blockdata_filepath=folder+"/map.bin",border_filepath=folder+"/border.bin")
            m["layout"]=LAKE_LAYOUT
            append_layout(l,layouts,by_layout,write,source(historical["border_filepath"]))
            # The underworks pass writes the safe landing mask after the cottage.
        elif name==ROAD:
            foothills(p,m)
        elif name==RIDGE:
            ridge(p,m)
        elif name==RESIDENCE:
            residence(p,m)
        elif name in MORTAR:
            i=MORTAR.index(name)
            cave(p,m,i)
            write(l["border_filepath"],write_words([CAVERN_VOID]*4))
            m["object_events"][0]["script"]=f"BlMortar_{i+1}Guide"
            m["bg_events"][0]["script"]=f"BlMortar_{i+1}Note"
        elif name in (MART,CENTER):
            # Preserve the public map IDs, script labels, two exits and
            # heal location. Dedicated layout IDs protect other services.
            old=l
            folder=f"data/layouts/{name}"
            l=dict(old,id=f"LAYOUT_BL_{'MAHOGANY_CENTER' if name==CENTER else 'MAHOGANY_MART'}",
                   name=name+"_Layout",blockdata_filepath=folder+"/map.bin",border_filepath=folder+"/border.bin")
            m["layout"]=l["id"]
            append_layout(l,layouts,by_layout,write,source(old["border_filepath"]))
            service(p,name==CENTER)
            pin_anchors(m,p,base)
        if name in (RESIDENCE,WORKSHOP):
            p.data = [(cell & 0xFC00) | (FLOOR & 0x3FF) if (cell & 0x3FF) in DISUSED_FLOOR_IDS
                      else cell for cell in p.data]
        if name in (TOWN,ROAD,RIDGE):
            pin_anchors(fields(name),p,base)
        if name==ROAD:
            p.restore(base,range(7),range(p.h))
            p.restore(base,range(p.w-7,p.w),range(p.h))
        if name==TOWN:
            # The owner-designed Gym and its entire forecourt are immutable.
            p.restore(base,range(6,16),range(26,37))
        maps[name]=m
        sizes[name]=(p.w,p.h)
        tiles[name]=p.data
    scripts={}
    for name,parent in NEW:
        if name not in maps:
            continue
        x,y,layout,map_id=ROOM_SITE[name]
        header=maps[parent]
        m,l,p=facility(name,header,len(header["warp_events"])-1,layout,map_id)
        append_layout(l,layouts,by_layout,write,write_words([0x0601]*4))
        maps[name]=m
        sizes[name]=(p.w,p.h)
        tiles[name]=p.data
        scripts[name]=name+"_MapScripts::\n    .byte 0\n"
    for label,line,kind in DIALOGUE:
        say(label,line,kind)
    return scripts
