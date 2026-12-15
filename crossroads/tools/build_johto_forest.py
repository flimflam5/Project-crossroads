"""Install the original Black Ledger woodland and park district.

All existing map and warp ordinals remain stable. The three new building
layouts have original footprints and furnishing plans using project tiles.
"""
import json
from pathlib import Path
import struct
from johto_original_maps import baseline_file, baseline_header

ROOT = Path(__file__).resolve().parents[2]
AZALEA = "AzaleaTown"
FOREST = "IlexForest"
RANCH = "JohtoRoute34"
PARK_ROAD = "JohtoRoute35"
PARK = "NationalPark"
WELL_TOP = "SlowpokeWell_1F"
WELL_DEEP = "SlowpokeWell_2F"
RESIDENCE = "AzaleaTown_Residence"
WORKSHOP = "AzaleaTown_Workshop"
DAYCARE = "JohtoRoute34_DayCare"
GATE = "IlexForest_NorthGate"
PAVILION = "JohtoParkPavilion"
NEW = ((DAYCARE, RANCH), (GATE, FOREST), (PAVILION, PARK))
OWNED = (AZALEA, FOREST, RANCH, PARK_ROAD, PARK, WELL_TOP, WELL_DEEP,
         RESIDENCE, WORKSHOP, DAYCARE, GATE, PAVILION)

GRASS, FLOWERS, PATH, PAVING, REEDS = 0x3001, 0x3004, 0x3121, 0x3202, 0x300D
TREES, WATER, SIGN = 0x04C6, 0x1170, 0x0403
FOREST_EDGE = ((0x05D4, 0x05D5), (0x05DC, 0x05DD))
CAVE_WALL, CAVE_VOID = 0x0629, 0x0645
CAVE_FLOOR, ROOM_FLOOR, ROOM_EDGE, LADDER = 0x3201, 0x3218, 0x0601, 0x323F


class Scene:
    def __init__(self, width, height, fill):
        self.width, self.height = width, height
        self.cells = [fill] * (width * height)

    def set(self, x, y, value):
        assert 0 <= x < self.width and 0 <= y < self.height, (x, y)
        self.cells[y * self.width + x] = value

    def get(self, x, y):
        return self.cells[y * self.width + x]

    def rect(self, x, y, w, h, value):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, value)

    def rows(self, x, y, rows):
        for dy, row in enumerate(rows):
            for dx, value in enumerate(row):
                self.set(x + dx, y + dy, value)

    def trail(self, points, value=PATH, width=3):
        for (x, y), (u, v) in zip(points, points[1:]):
            assert x == u or y == v, ((x, y), (u, v))
            for yy in range(min(y, v), max(y, v) + 1):
                for xx in range(min(x, u), max(x, u) + 1):
                    x0, y0 = (xx - width // 2, yy) if x == u else (xx, yy - width // 2)
                    self.rect(x0, y0, width if x == u else 1, 1 if x == u else width, value)
        for x, y in points[1:-1]:
            self.rect(x - width // 2, y - width // 2, width, width, value)

    def pond(self, spans):
        for y, x, length in spans:
            self.rect(x, y, length, 1, WATER)

    def flowers(self, points):
        for x, y in points:
            self.set(x, y, FLOWERS)

    def forest_edge(self):
        for y in range(0, self.height - 1, 2):
            for x in range(0, self.width - 1, 2):
                if all(self.get(a, b) == TREES for a in (x, x + 1) for b in (y, y + 1)):
                    self.rows(x, y, FOREST_EDGE)


def portal(x, y, destination, entrance):
    return dict(x=x, y=y, elevation=0, dest_map=destination, dest_warp_id=str(entrance))


def actor(x, y, label, graphic, facing="DOWN"):
    return dict(graphics_id="OBJ_EVENT_GFX_" + graphic, x=x, y=y, elevation=3,
                movement_type="MOVEMENT_TYPE_FACE_" + facing, movement_range_x=0, movement_range_y=0,
                trainer_type="TRAINER_TYPE_NONE", trainer_sight_or_berry_tree_id="0",
                script=label, flag="0")


def sign(scene, header, x, y, label, text, say, artwork=SIGN):
    scene.set(x, y, artwork)
    header["bg_events"].append(dict(type="sign", x=x, y=y, elevation=0,
                                    player_facing_dir="BG_EVENT_PLAYER_FACING_ANY", script=label))
    say(label, text, "SIGN")


def new_room(name, id_, section, width, height):
    cells = Scene(width, height, ROOM_EDGE)
    cells.rect(1, 2, width - 2, height - 3, ROOM_FLOOR)
    cells.rect(1, 0, width - 2, 1, 0x0605)
    cells.rect(1, 1, width - 2, 1, 0x060D)
    header = dict(id=id_, name=name, music="MUS_LITTLEROOT", region="REGION_HOENN",
                  region_map_section=section, requires_flash=False, weather="WEATHER_NONE",
                  map_type="MAP_TYPE_INDOOR", allow_cycling=False, allow_escaping=False,
                  allow_running=True, show_map_name=False, battle_scene="MAP_BATTLE_SCENE_NORMAL",
                  connections=None, object_events=[], warp_events=[], coord_events=[], bg_events=[])
    return header, cells


def climate_room(width, height, floor=ROOM_FLOOR):
    scene = Scene(width, height, ROOM_EDGE)
    scene.rect(1, 2, width - 2, height - 3, floor)
    scene.rect(1, 0, width - 2, 1, 0x0605)
    scene.rect(1, 1, width - 2, 1, 0x060D)
    return scene


def publish_room(name, scene, header, maps, sizes, tiles, layouts, by_layout, write, *, cave_layout=False):
    directory = f"data/layouts/{name}"
    id_ = "LAYOUT_BLACK_LEDGER_" + header["id"].removeprefix("MAP_")
    layout = dict(id=id_, name=name+"BlackLedger_Layout", width=scene.width, height=scene.height,
                  primary_tileset="gTileset_General" if cave_layout else "gTileset_Building",
                  secondary_tileset="gTileset_Cave" if cave_layout else "gTileset_WesternInteriors",
                  border_filepath=directory+"/black-ledger-border.bin", blockdata_filepath=directory+"/black-ledger.bin",
                  layout_version="emerald")
    if id_ not in by_layout:
        layouts.append(layout)
        by_layout[id_] = layout
    else:
        assert by_layout[id_] == layout
    header["layout"] = id_
    maps[name], sizes[name], tiles[name] = header, (scene.width, scene.height), scene.cells
    write(layout["border_filepath"], struct.pack("<4H", *([CAVE_VOID if cave_layout else ROOM_EDGE] * 4)))


def building(scene, x, y, start, width, height, door_offset):
    for dy in range(height):
        for dx in range(width):
            bits = 0x3000 if dx == door_offset and dy == height - 1 else 0x0400
            scene.set(x + dx, y + dy, bits | (start + dy * width + dx))
    return x + door_offset, y + height - 1


def connect_room(source, scene, x, y, target, target_scene, u, v, interior=0x0208):
    source_index, target_index = len(source["warp_events"]), len(target["warp_events"])
    source["warp_events"].append(portal(x, y, target["id"], target_index))
    target["warp_events"].append(portal(u, v, source["id"], source_index))
    target_scene.set(u, v, interior)
    assert scene.get(x, y) & 0x0C00 == 0


def azalea(maps, sizes, layouts, by_layout, write, say):
    # The original Gym and kiln stamp logic still owns the old layout and
    # tilesets. The town loads a separate canvas built around those exact
    # accepted facades, the service buildings and unchanged scrolling seams.
    header = baseline_header(AZALEA)
    base = by_layout[header["layout"]]
    scene = Scene(*sizes[AZALEA], GRASS)
    data = baseline_file(base["blockdata_filepath"])
    scene.cells = list(struct.unpack(f"<{len(data) // 2}H", data))
    # Convert former blank hedge rectangles in the public outer lanes to
    # fully layered native tree pairs. All collision flags stay solid.
    for x,y in ((7,6),(14,6),(7,16),(14,16),(28,16),(35,16),
                (7,26),(14,26),(28,26),(35,26),(7,36),(14,36),(28,36),(35,36)):
        for a,b in ((x,y),(x,y+2)):
            if all(scene.get(a+dx,b+dy)==TREES for dx in (0,1) for dy in (0,1)):
                scene.rows(a,b,FOREST_EDGE)
    # The original wayside garden, north of the western firebreak entrance.
    scene.trail([(11,14),(11,20),(5,20),(5,18)],width=1,value=PAVING)
    scene.flowers([(4,17),(4,18),(4,19),(6,16),(6,17),(6,18),(9,16),(9,17),(9,18),
                   (10,17),(10,18),(27,7),(27,8),(30,8),(30,9)])
    sign(scene,header,6,19,"BLForest_AzaleaGarden",
         "AZALEA GARDEN. Town volunteers tend these beds below the clinic. WEST to ILEX FOREST.",say)
    # Set back a small listening court from the Well entrance and road.
    scene.trail([(38,28),(38,30),(39,30)],width=1,value=PAVING)
    scene.flowers([(37,29),(37,30),(37,31),(39,29),(39,31),(40,29),(40,30),(40,31)])
    sign(scene,header,38,31,"BLForest_AzaleaWellPost",
         "WELL COURT. Listen for the sound of water before going below. The town ladder is north of this court.",say)
    # Retain these four roofs, but give the north fascia the same body
    # collision as the wall directly under it. Do not restamp the kiln/Gym.
    for x,y in ((22,5),(33,9),(8,10),(32,30)):
        for xx in range(x,x+4):
            scene.set(xx,y,0x400|(scene.get(xx,y)&1023))
    layout_id = "LAYOUT_LEDGER_AZALEA_TOWN"
    layout = dict(base,id=layout_id,name="LedgerAzaleaTown_Layout",
                  blockdata_filepath="data/layouts/LedgerAzaleaTown/map.bin",
                  border_filepath="data/layouts/LedgerAzaleaTown/border.bin")
    if layout_id not in by_layout:
        layouts.append(layout)
        by_layout[layout_id] = layout
    else:
        assert by_layout[layout_id] == layout
    write(layout["border_filepath"], baseline_file(base["border_filepath"]))
    header["layout"] = layout_id
    maps[AZALEA] = header
    return scene


def woodland(maps, widths, say):
    m = maps[FOREST]
    s = Scene(*widths[FOREST], TREES)
    # Two old firebreaks define the route. The deeper pool has a continuous
    # public loop around it, with west glades attached from two directions.
    s.rect(4, 11, 13, 8, GRASS)
    s.rect(9, 23, 15, 13, GRASS)
    s.rect(23, 12, 12, 11, GRASS)
    s.rect(27, 29, 7, 9, GRASS)
    s.rect(14, 4, 13, 8, GRASS)
    s.trail([(20, 5), (20, 14), (25, 14), (25, 24), (18, 24), (18, 35), (27, 35), (27, 26), (39, 26)])
    s.trail([(8, 16), (9, 16), (9, 28), (18, 28)], PATH, 2)
    s.trail([(16, 14), (16, 12), (20, 12)], width=2, value=PATH)
    s.pond([(y, x, w) for y,x,w in [(15,28,4),(16,27,6),(17,27,6),(18,27,6),(19,28,5),(20,29,3)]])
    s.rect(14, 26, 2, 3, REEDS)
    s.rect(11, 31, 4, 3, REEDS)
    s.flowers([(6,13),(6,14),(7,14),(22,21),(21,21),(31,31),(30,32),(20,33),(19,34)])
    s.forest_edge()
    # The original eastern lane and scrolling buffer must draw identically
    # from Azalea. The final six columns use only shared neutral ground/trees.
    s.rect(32, 24, 2, 3, PAVING)
    s.rect(34, 23, 6, 3, PAVING)
    s.rect(34, 20, 6, 3, TREES)
    s.rect(34, 26, 6, 3, TREES)
    m["connections"] = [c for c in m["connections"] if c["map"] != maps[RANCH]["id"]]
    existing = m["object_events"][0]
    existing.update(x=30, y=24)
    s.set(30, 24, GRASS)
    m["bg_events"] = []
    sign(s, m, 31, 27, "BLForest_EastPost", "ILEX FOREST. East to AZALEA. Follow the firebreak north for the gate and the ranch.", say)
    sign(s, m, 14, 24, "BLForest_PoolPost", "The spring drains into the low meadow. The west firebreak circles back to the main road.", say)
    s.set(11, 16, GRASS)
    m["object_events"].append(actor(11, 16, "BLForest_Warden", "MAN_4", "RIGHT"))
    say("BLForest_Warden", "We leave windfall where it lands, except across the firebreaks. The paths stay open in both directions.")
    return s, building(s, 19, 3, 0x3DF, 3, 3, 1)


def ranch_road(maps, sizes, say):
    m = maps[RANCH]
    s = Scene(*sizes[RANCH], TREES)
    s.rect(4, 5, 19, 12, GRASS)
    s.rect(8, 16, 15, 13, GRASS)
    s.rect(9, 29, 16, 11, GRASS)
    s.rect(4, 26, 8, 14, GRASS)
    s.pond([(y,3,4 if y>6 else 3) for y in range(5,22)])
    s.trail([(14,0),(14,7),(11,7),(11,20),(17,20),(17,34),(13,34),(13,38)])
    s.trail([(17,25),(9,25),(9,32),(6,32)], width=2)
    s.trail([(17,20),(21,20),(21,10)], width=2)
    s.rect(18, 23, 4, 4, REEDS)
    s.rect(6, 34, 4, 3, REEDS)
    s.flowers([(7,30),(7,31),(14,11),(15,10),(21,8),(20,7),(18,37),(19,37)])
    s.forest_edge()
    s.rect(13, 0, 3, 4, PAVING)
    s.rect(11, 39, 5, 2, GRASS)
    m["connections"] = [c for c in m["connections"] if c["map"] != maps[FOREST]["id"]]
    m["object_events"][0].update(x=19, y=19)
    m["bg_events"] = []
    sign(s, m, 16, 6, "BLForest_RanchPost", "ROUTE 34. North to GOLDENROD. The Day Care is in the west pasture.", say)
    sign(s, m, 16, 39, "BLForest_GatePost", "South gate to ILEX FOREST. The road continues east to AZALEA.", say)
    day = building(s, 8, 9, 0x3C7, 4, 3, 2)
    s.rect(9, 12, 2, 1, PATH)
    m["object_events"].append(actor(8, 13, "Route117_EventScript_DaycareMan", "OLD_MAN", "RIGHT"))
    sign(s, m, 8, 12, "BLForest_DayCarePost", "DAY CARE. Speak to the attendant inside to leave a Pokemon in care.", say)
    gate = building(s, 11, 39, 0x3DF, 3, 3, 1)
    s.rect(11, 42, 3, 1, PATH)
    s.trail([(15,38),(15,42),(13,42)], value=PATH, width=1)
    return s, day, gate


def park_road(maps, sizes, previous, say):
    m = maps[PARK_ROAD]
    s = Scene(*sizes[PARK_ROAD], TREES)
    s.rect(4, 4, 13, 13, GRASS)
    s.rect(11, 11, 14, 14, GRASS)
    s.rect(4, 23, 14, 8, GRASS)
    s.rect(13, 25, 10, 6, GRASS)
    s.pond([(y, x, w) for y,x,w in [(7,5,5),(8,4,7),(9,4,7),(10,4,7),(11,5,6),(12,6,4)]])
    s.trail([(14,0),(14,8),(18,8),(18,18),(13,18),(13,28),(14,28),(14,35)])
    s.trail([(18,15),(23,15),(23,4)], width=2)
    s.trail([(6,13),(12,13),(12,15),(18,15)], width=2)
    s.rect(5, 24, 4, 4, REEDS)
    s.rect(20, 20, 3, 4, REEDS)
    s.flowers([(4,14),(5,14),(5,13),(14,23),(15,23),(16,24),(20,27),(20,28)])
    s.forest_edge()
    # Exact old road and both supplied north-warp behaviors.
    for y in range(5):
        for x in (23,24):
            s.set(x, y, previous[y*s.width+x])
    s.rect(13, 0, 3, 4, PAVING)
    s.rect(13, 32, 3, 4, PAVING)
    m["object_events"][0].update(x=16, y=18)
    m["bg_events"] = []
    sign(s, m, 19, 14, "BLForest_Route35Post", "ROUTE 35. North to NATIONAL PARK. The northeast spur leads to ROUTE 36.", say)
    return s


def park(maps, sizes, previous, say):
    m = maps[PARK]
    s = Scene(*sizes[PARK], TREES)
    s.rect(4, 5, 31, 30, GRASS)
    s.trail([(20,39),(20,31),(9,31),(9,12),(15,12),(15,8),(31,8),(31,20),(39,20)], value=PAVING)
    s.trail([(20,31),(29,31),(29,22),(31,22)], value=PAVING)
    s.trail([(9,22),(17,22),(17,18),(29,18)], width=2)
    s.pond([(y,x,w) for y,x,w in [(23,20,5),(24,19,7),(25,19,7),(26,19,6),(27,20,5)]])
    for x,y in ((13,10),(14,10),(14,11),(22,10),(23,10),(22,11),(6,24),(7,24),(6,25),
                (14,27),(14,28),(16,26),(32,23),(32,24),(34,22),(33,32),(32,33)):
        s.set(x, y, FLOWERS)
    s.rect(24, 11, 4, 4, REEDS)
    s.rect(11, 15, 3, 4, REEDS)
    s.forest_edge()
    s.rect(20-1, 36, 3, 4, PAVING)
    s.rect(35, 19, 4, 3, PAVING)
    for y in (19, 20, 21):
        s.set(39, y, previous[y*s.width+39])
    m["object_events"][0].update(x=26, y=31)
    m["bg_events"] = []
    sign(s, m, 22, 33, "BLForest_ParkPost", "NATIONAL PARK. East gate to ROUTE 36. South trail to GOLDENROD.", say)
    sign(s, m, 22, 22, "BLForest_ParkPool", "Please leave the pond plants undisturbed. The paved loop runs around the water.", say)
    pavilion = building(s, 17, 11, 0x3D3, 4, 3, 2)
    s.trail([(19,14),(19,18)], value=PAVING, width=2)
    return s, pavilion


def cave(sizes, maps, say, name, upper):
    m = maps[name]
    s = Scene(*sizes[name], CAVE_VOID)
    # The upper floor is a broad rain reservoir. The lower gallery follows
    # an offset channel between two springs. Existing ladder IDs are kept.
    spans = (
        [(2,13,12),(3,11,15),(4,10,16),(5,8,17),(6,7,18),(7,5,20),(8,4,21),
         (9,3,22),(10,3,22),(11,3,21),(12,3,21),(13,4,20),(14,4,20),(15,5,18),
         (16,6,17),(17,7,14),(18,7,12),(19,7,11),(20,8,10)]
        if upper else
        [(2,16,10),(3,14,12),(4,13,13),(5,11,15),(6,10,15),(7,8,17),(8,6,18),
         (9,5,19),(10,4,20),(11,3,21),(12,3,20),(13,3,20),(14,3,19),(15,3,18),
         (16,3,18),(17,4,16),(18,4,15),(19,5,13),(20,6,10)]
    )
    floor = {(x,y) for y,start,w in spans for x in range(start,start+w)}
    for x,y in sorted(floor):
        s.set(x,y,CAVE_FLOOR)
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            adjacent=(x+dx,y+dy)
            if adjacent not in floor:
                s.set(*adjacent, CAVE_WALL)
    if upper:
        s.pond([(8,8,4),(9,7,6),(10,6,9),(11,6,9),(12,6,8),(13,7,7),(14,8,5)])
        shelves = [(16,10),(17,10),(18,10),(19,10),(18,11),(19,11),(18,12),(19,12)]
    else:
        s.pond([(7,14,6),(8,13,8),(9,12,9),(10,10,11),(11,8,11),(12,8,10),(13,9,8),(14,10,6),(15,12,4)])
        shelves = [(7,8),(8,8),(9,8),(6,17),(7,17),(6,18),(8,18)]
    for x,y in shelves:
        s.set(x,y,0x062C)
    for e in m["warp_events"]:
        s.set(e["x"],e["y"],LADDER)
    m["object_events"][0].update(x=21 if upper else 20, y=7 if upper else 15)
    m["bg_events"] = []
    sign(s,m,18 if upper else 8,17 if upper else 15,"BLForest_WellUpperPost" if upper else "BLForest_WellLowerPost",
         "SLOWPOKE WELL. Town access is by the south ladder." if upper else "LOWER WELL. This shelf loops around the water and leads back to the upper chamber.",
         say,artwork=0x0603)
    x,y=(13,17) if upper else (22,8)
    m["object_events"].append(actor(x,y,"BLForest_WellSlowpoke","SLOWPOKE","LEFT"))
    return s


def install(maps, sizes, tiles, layouts, by_layout, write, say):
    if not all(n in maps for n in OWNED if n not in dict(NEW)):
        return {}
    def commit(name, scene):
        sizes[name], tiles[name] = (scene.width, scene.height), scene.cells
    def room(name, header, scene, *, cave_layout=False):
        publish_room(name, scene, header, maps, sizes, tiles, layouts, by_layout, write, cave_layout=cave_layout)
    # Stage the public geography first so connection indices are assigned from
    # the final exposed doors, after the predecessor's Route 36 hook.
    commit(AZALEA, azalea(maps, sizes, layouts, by_layout, write, say))
    forest_scene, forest_gate = woodland(maps, sizes, say)
    ranch_scene, day_front, ranch_gate = ranch_road(maps, sizes, say)
    park_scene, park_front = park(maps, sizes, tiles[PARK], say)
    park_road_scene = park_road(maps, sizes, tiles[PARK_ROAD], say)
    for name, land in ((FOREST,forest_scene),(RANCH,ranch_scene),(PARK,park_scene),
                       (PARK_ROAD,park_road_scene)):
        commit(name, land)
    for name, upper in ((WELL_TOP,True),(WELL_DEEP,False)):
        room(name, maps[name], cave(sizes,maps,say,name,upper), cave_layout=True)
    say("BLForest_WellSlowpoke", "Sloooow...")

    day, day_indoor = new_room(DAYCARE, "MAP_JOHTO_ROUTE34_DAY_CARE", "MAPSEC_JOHTO_ROUTE_34", 14, 12)
    day_indoor.rows(2, 5, [[0x0705,0x060A,0x060A,0x060A,0x060A,0x060A,0x070D]])
    day_indoor.rows(10, 2, [[0x0781,0x0782,0x0719],[0x06A0,0x06A1,ROOM_FLOOR]])
    day_indoor.rows(9, 7, [[0x3394,0x3395,0x3395,0x3396],
                          [0x339E,0x339D,0x339D,0x339F],
                          [0x33A4,0x33A5,0x33A5,0x33A6]])
    day_indoor.rows(2, 2, [[0x065A,0x065B],[0x0662,0x0663]])
    day["object_events"] = [actor(5, 4, "Route117_PokemonDayCare_EventScript_DaycareWoman","OLD_WOMAN")]
    sign(day_indoor,day,11,3,"BLForest_CareNotice","An attendant can care for two Pokemon at a time. Leave enough room for your team to travel.",say,artwork=0x064C)
    connect_room(maps[RANCH], ranch_scene, *day_front, day, day_indoor, 6, 11)
    day["warp_events"].append(portal(7,11,maps[RANCH]["id"],len(maps[RANCH]["warp_events"])-1))
    day_indoor.set(7,11,0x0209)
    room(DAYCARE,day,day_indoor)

    gate, gate_indoor = new_room(GATE,"MAP_ILEX_FOREST_NORTH_GATE","MAPSEC_ILEX_FOREST",12,14)
    # On the slope, a two-leaf stair opens to the northern terrace. South
    # travellers use the full pair of threshold mats facing the forest.
    gate_indoor.rect(2, 3, 1, 6, 0x0705)
    gate_indoor.rect(5, 3, 2, 9, 0x339D)
    gate_indoor.set(9, 2, 0x064C)
    gate_indoor.set(10, 2, 0x0719)
    gate_indoor.rows(8, 8, [[0x0692,0x0693],[0x06B0,0x06B1]])
    gate["object_events"] = [actor(1, 5,"BLForest_GateKeeper","POLICEMAN","RIGHT")]
    say("BLForest_GateKeeper","The north stairs lead to the ranch road. The south door opens onto the woods.")
    sign(gate_indoor,gate,9,4,"BLForest_GateNotice","The west firebreak makes a loop. Keep to the paths during rain.",say,artwork=0x064C)
    connect_room(maps[FOREST],forest_scene,*forest_gate,gate,gate_indoor,5,13)
    gate["warp_events"].append(portal(6,13,maps[FOREST]["id"],len(maps[FOREST]["warp_events"])-1))
    gate_indoor.set(6,13,0x0209)
    connect_room(maps[RANCH],ranch_scene,*ranch_gate,gate,gate_indoor,5,2,0x33FC)
    gate["warp_events"].append(portal(6,2,maps[RANCH]["id"],len(maps[RANCH]["warp_events"])-1))
    gate_indoor.set(6,2,0x33FC)
    room(GATE,gate,gate_indoor)

    visitor, inside = new_room(PAVILION,"MAP_JOHTO_PARK_PAVILION","MAPSEC_NATIONAL_PARK",16,11)
    inside.rows(3,5,[[0x3394,0x3395,0x3395,0x3395,0x3396],
                     [0x339E,0x339D,0x339D,0x339D,0x339F],
                     [0x33A4,0x33A5,0x33A5,0x33A5,0x33A6]])
    inside.rows(10,6,[[0x0692,0x0693],[0x06B0,0x06B1]])
    inside.rows(2,2,[[0x0781,0x0782,0x0781,0x0782]])
    inside.set(11,2,0x0719)
    inside.set(13,2,0x0719)
    visitor["object_events"] = [actor(9,3,"BLForest_PavilionKeeper","WOMAN_1")]
    say("BLForest_PavilionKeeper","The southern trail leads toward the city. The east gate opens onto Route 36.")
    sign(inside,visitor,3,2,"BLForest_PavilionTrailMap","The pond is south of this pavilion. Follow the paved perimeter to either gate.",say,artwork=0x0782)
    connect_room(maps[PARK],park_scene,*park_front,visitor,inside,7,10)
    visitor["warp_events"].append(portal(8,10,maps[PARK]["id"],len(maps[PARK]["warp_events"])-1))
    inside.set(8,10,0x0209)
    room(PAVILION,visitor,inside)

    for name in (RESIDENCE,WORKSHOP):
        m=maps[name]
        fitted=climate_room(*sizes[name])
        if name==RESIDENCE:
            fitted.rows(2,2,[[0x065A,0x065B,0x0781,0x0782],[0x0662,0x0663,ROOM_FLOOR,ROOM_FLOOR]])
            fitted.rows(6,4,[[0x3394,0x3395,0x3395,0x3395,0x3396],
                             [0x339E,0x339D,0x339D,0x339D,0x339F],
                             [0x339E,0x339D,0x339D,0x339D,0x339F],
                             [0x33A4,0x33A5,0x33A5,0x33A5,0x33A6]])
            fitted.rows(7,5,[[0x0692,0x0693],[0x06B0,0x06B1]])
            fitted.set(12,2,0x0719)
            fitted.set(11,2,0x0782)
        else:
            fitted.rows(2,2,[[0x0681,0x0682,0x0781,0x0782,0x0719]])
            fitted.rows(7,2,[[0x06A0,0x06A1,0x0781,0x0782],[0x06B8,0x06B9,0x0681,0x0682]])
            fitted.rows(2,6,[[0x0681,0x0682,0x0681,0x0682],[0x06A0,0x06A1,ROOM_FLOOR,ROOM_FLOOR]])
            fitted.rect(8,6,4,2,0x33A6)
            fitted.set(11,2,0x0782)
        fitted.set(6,11,0x0208)
        room(name,m,fitted)

    return {name: f"{name}_MapScripts::\n    .byte 0\n" for name,_ in NEW}
