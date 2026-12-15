#!/usr/bin/env python3
"""Run actual continue C source on host using fixture engine types; not an emulator.

Compiles the unchanged C function bodies, embeds generated real masks and loads
actual candidate map.bin files. Engine functions and save structs are minimal
mocks; no ROM, user's save, hardware graphics or game ABI are exercised.
"""
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parents[2]
source = (R / 'src/crossroads_continue.c').read_text()
source = re.sub(r'^#include "(data/johto_original_[^"]+)"',
                lambda match: (R / 'src' / match.group(1)).read_text(), source, flags=re.M)
source = re.sub(r'^#include .*\n', '', source, flags=re.M)
# The shared Continue routine checks the eight private New Bark layouts. Use
# the same engine predicate when running the historical Union/Crossroads matrix.
town_source = (R / 'src/crossroads_new_bark_continue.c').read_text()
town_predicate = re.search(r'bool32 Crossroads_IsNewBarkLayout\(u16 layout\)\n\{.*?^\}', town_source, re.M | re.S).group()
source = town_predicate + '\n' + source

def embedded(match):
    data = (R / match.group(1)).read_bytes()
    return '{' + ','.join(map(str, data)) + '}'
source = re.sub(r'INCBIN_U8\("([^"\n]+)"\)', embedded, source)
layouts = json.loads((R / 'data/layouts/layouts.json').read_text())['layouts']
layout_ids = {v['id']: i + 1 for i, v in enumerate(layouts)}
groups = json.loads((R / 'data/maps/map_groups.json').read_text())
map_ids = {}
for group_id, group_name in enumerate(groups['group_order']):
    for map_id, name in enumerate(groups[group_name]):
        data = json.loads((R / 'data/maps' / name / 'map.json').read_text())
        map_ids[data['id']] = (group_id << 8) | map_id
required_maps = ['MAP_JOHTO_ROUTE36','MAP_UNION_CAVE_1_F','MAP_UNION_CAVE_2_F','MAP_UNION_CAVE_3_F',
                 'MAP_CHERRYGROVE_CITY','MAP_CHERRYGROVE_CITY_POKEMON_CENTER_1_F','MAP_CHERRYGROVE_CITY_MART','MAP_AZALEA_TOWN','MAP_ECRUTEAK_CITY','MAP_VIOLET_CITY','MAP_OLIVINE_CITY','MAP_RUINS_OF_ALPH','MAP_JOHTO_ROUTE30','MAP_JOHTO_ROUTE31','MAP_JOHTO_ROUTE29','MAP_JOHTO_ROUTE46','MAP_JOHTO_ROUTE33',
                 'MAP_RUINS_OF_ALPH_UNDERGROUND_HALL','MAP_RUINS_OF_ALPH_HALL_ENTRANCE']
required_layouts = ['LAYOUT_HGSS_RUINS_ALPH_WORLD','LAYOUT_HGSS_ROUTE36','LAYOUT_JOHTO_ROUTE36','LAYOUT_CHERRYGROVE_CITY','LAYOUT_HGSS_CHERRYGROVE','LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_1F','LAYOUT_HGSS_ECRUTEAKCITY_MART','LAYOUT_OLIVINE_POKEMON_CENTER_1F','LAYOUT_MART','LAYOUT_JOHTO_ROUTE29','LAYOUT_HGSS_JOHTO_ROUTE29','LAYOUT_HGSS_ROUTE46_GATE_APPROACH','LAYOUT_JOHTO_ROUTE30','LAYOUT_HGSS_ROUTE30','LAYOUT_UNION_CAVE_1_F','LAYOUT_UNION_CAVE_2_F','LAYOUT_UNION_CAVE_3_F',
                    'LAYOUT_HGSS_UNION_CAVE_1_F','LAYOUT_HGSS_UNION_CAVE_2_F','LAYOUT_HGSS_UNION_CAVE_3_F',
                    'LAYOUT_RUINS_OF_ALPH','LAYOUT_HGSS_RUINS_OF_ALPH',
                    'LAYOUT_RUINS_OF_ALPH_UNDERGROUND_HALL','LAYOUT_HGSS_RUINS_HALL_EXPANDED','LAYOUT_RUINS_OF_ALPH_HALL_ENTRANCE']
required_maps += ['MAP_JOHTO_ROUTE36','MAP_JOHTO_ROUTE37']
required_layouts += ['LAYOUT_JOHTO_ROUTE36','LAYOUT_HGSS_ROUTE36','LAYOUT_JOHTO_ROUTE37','LAYOUT_HGSS_JOHTO_ROUTE37']
required_layouts.extend(re.findall(r'case (LAYOUT_\w+):', town_predicate))
required_maps.extend(re.findall(r'case (MAP_\w+):', source))
required_maps.extend(re.findall(r'MAP_(?:GROUP|NUM)\((MAP_\w+)\)', source))
required_layouts.extend(re.findall(r'mapLayoutId == (LAYOUT_\w+)', source))
defines = ''.join(f'#define {n} {map_ids[n]}\n' for n in dict.fromkeys(required_maps))
defines += ''.join(f'#define {n} {layout_ids[n]}\n' for n in dict.fromkeys(required_layouts))
prelude = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
typedef int16_t s16; typedef int32_t bool32;
#define TRUE 1
#define FALSE 0
#define MAP_GROUP(id) ((id) >> 8)
#define MAP_NUM(id) ((id) & 255)
#define MAPGRID_COLLISION_MASK 0x0c00
#define MAPGRID_METATILE_ID_MASK 0x03ff
#define METATILE_ATTRIBUTE_BEHAVIOR 0
#define MOVEMENT_TYPE_FACE_DOWN 8
#define OBJ_EVENT_GFX_WOMAN_3 33
#define OBJ_EVENT_GFX_MAN_1 34
#define OBJ_EVENT_GFX_WOMAN_5 35
#define OBJ_EVENT_GFX_EXPERT_M 36
#define OBJ_EVENT_GFX_NURSE 37
#define OBJ_EVENT_GFX_SAILOR 38
#define OBJ_EVENT_GFX_MART_EMPLOYEE 39
#define OBJ_EVENT_GFX_MAN_3 40
#define MOVEMENT_TYPE_FACE_RIGHT 9
#define MAP_OFFSET 7
#define WARP_ID_NONE -1
#define OBJECT_EVENTS_COUNT 16
#define OBJ_EVENT_GFX_JOE_SURFING 0x3f09
#define OBJ_EVENT_GFX_BRENDAN_SURFING 22
#define OBJ_EVENT_GFX_MAY_SURFING 23
#define PLAYER_AVATAR_STATE_NORMAL 0
#define HEAL_LOCATION_OLIVINE_CITY 1
#define HEAL_LOCATION_ECRUTEAK_CITY 2
#define HEAL_LOCATION_VIOLET_CITY 3
#define AZALEA_KILN_ORIGIN_X 19
#define AZALEA_KILN_ORIGIN_Y 30
#define AZALEA_KILN_WIDTH 4
#define AZALEA_KILN_HEIGHT 4
struct Coords { s16 x, y; };
struct ObjectEvent { unsigned isPlayer, active; u16 graphicsId; u8 spriteId, localId, mapGroup, mapNum, movementType; struct Coords initialCoords, currentCoords, previousCoords; };
struct WarpData { s16 mapGroup, mapNum, warpId, x, y; };
struct MapLayout { int width, height; const u16 *map; int isFrlg; };
struct Event { s16 x, y; };
struct ObjectEventTemplate { s16 x, y; u16 graphicsId; u8 localId, movementType; };
struct Events { u32 warpCount, objectEventCount; struct Event *warps; struct ObjectEventTemplate *objectEvents; };
struct MapHeader { const struct MapLayout *mapLayout; u16 mapLayoutId; struct Events *events; } gMapHeader;
static struct MapHeader b1header;
static struct MapLayout b1layout;
static struct Events b1events;
static u16 b1cells[32 * 64];
static const struct MapHeader *Overworld_GetMapHeaderByGroupAndId(int group, int num) {
    assert(group == MAP_GROUP(MAP_UNION_CAVE_2_F) && num == MAP_NUM(MAP_UNION_CAVE_2_F));
    return &b1header;
}
struct Save1 { struct WarpData location, lastHealLocation; u16 mapLayoutId; u8 mapView[128]; struct Coords pos; struct ObjectEvent objectEvents[OBJECT_EVENTS_COUNT]; u8 preserved[128]; } s1;
struct Save2 { u8 playerGender; } s2;
struct Save1 *gSaveBlock1Ptr = &s1; struct Save2 *gSaveBlock2Ptr = &s2;
struct ObjectEvent gObjectEvents[OBJECT_EVENTS_COUNT];
static int setLayoutCalls, healCalls;
static u32 mockBehavior;
static u32 GetAttributeByMetatileIdAndMapLayout(u16 id, u8 type, int isFrlg) { (void)id; (void)type; (void)isFrlg; return mockBehavior; }
static int MetatileBehavior_IsSurfableWaterOrUnderwater(u8 behavior) { return behavior==0x10 || behavior==0x15; }
static int Johto_IsExplorationGroup(int group) { return group == MAP_GROUP(MAP_UNION_CAVE_1_F) || group == MAP_GROUP(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL); }
static void SetLastHealLocationWarp(int value) { (void)value; healCalls++; }
static void SetCurrentMapLayout(u16 id) { gSaveBlock1Ptr->mapLayoutId = id; setLayoutCalls++; }
static void CpuFill16(int value, void *dst, size_t size) { memset(dst, value, size); }
static u16 GetPlayerAvatarGraphicsIdByStateIdAndGender(int state, int gender) { (void)state; (void)gender; return 42; }
'''
harness = r'''
static u16 cells[32 * 96];
static struct MapLayout layout;
static struct Events events;
static struct ObjectEventTemplate eventObjects[16];
static struct Event eventWarps[16];
static void init(int map, int oldLayout, int newLayout, int height) {
    char path[128]; FILE *f;
    memset(&s1,0,sizeof(s1)); memset(&s2,0,sizeof(s2)); memset(gObjectEvents,0,sizeof(gObjectEvents));
    memset(&events,0,sizeof(events)); memset(eventObjects,0,sizeof(eventObjects)); memset(eventWarps,0,sizeof(eventWarps));
    memset(s1.preserved,0xa5,sizeof(s1.preserved)); memset(s1.mapView,0x5a,sizeof(s1.mapView));
    s1.location.mapGroup = MAP_GROUP(map); s1.location.mapNum = MAP_NUM(map); s1.mapLayoutId = oldLayout;
    s1.lastHealLocation.mapGroup = 4; s1.lastHealLocation.warpId = WARP_ID_NONE;
    events.warps=eventWarps; events.objectEvents=eventObjects;
    snprintf(path,sizeof(path),"data/layouts/HgssUnionCave_%dF/map.bin", map-MAP_UNION_CAVE_1_F+1);
    f=fopen(path,"rb"); assert(f); assert(fread(cells,2,32*height,f)==(size_t)(32*height)); fclose(f);
    f=fopen("data/layouts/HgssUnionCave_2F/map.bin","rb"); assert(f); assert(fread(b1cells,2,32*64,f)==32*64); fclose(f);
    memset(&b1events,0,sizeof(b1events)); b1layout.width=32; b1layout.height=64; b1layout.map=b1cells;
    b1header.mapLayout=&b1layout; b1header.mapLayoutId=LAYOUT_HGSS_UNION_CAVE_2_F; b1header.events=&b1events;
    layout.width=32; layout.height=height; layout.map=cells;
    gMapHeader.mapLayout=&layout; gMapHeader.mapLayoutId=newLayout; gMapHeader.events=&events;
    setLayoutCalls=healCalls=0;
    s1.objectEvents[0].isPlayer=1; s1.objectEvents[0].spriteId=127;
    s1.objectEvents[0].graphicsId=0x2a00; gObjectEvents[0].isPlayer=1; gObjectEvents[0].graphicsId=42;
}
static void at(int i) {
    s1.pos.x=i%32; s1.pos.y=i/32;
    s1.objectEvents[0].currentCoords.x=gObjectEvents[0].currentCoords.x=s1.pos.x+MAP_OFFSET;
    s1.objectEvents[0].currentCoords.y=gObjectEvents[0].currentCoords.y=s1.pos.y+MAP_OFFSET;
}
static void setSurf(void) { u16 v=OBJ_EVENT_GFX_JOE_SURFING; s1.objectEvents[0].graphicsId=(v>>8)|(v<<8); gObjectEvents[0].graphicsId=v; }
static int find(const u8 *m,int n,int yes,int no,int oldBounds) {
    for(int i=0;i<n;i++) if((m[i]&yes)==yes && !(m[i]&no) && (!oldBounds || (i%32<28 && i/32<22))) return i;
    return -1;
}
static void unchangedData(void) { for(size_t i=0;i<sizeof(s1.preserved);i++)assert(s1.preserved[i]==0xa5); assert(!healCalls); }
static int posIndex(void) { return s1.pos.y*32+s1.pos.x; }
static void run(int map,int legacy,int modern,int height,const u8 *mask) {
    int total=32*height, pub=find(mask,total,4,0,0), isolated=find(mask,total,1,4,1), water=find(mask,total,2,0,0), invalid=find(mask,total,0,7,1);
    assert(pub>=0 && isolated>=0 && water>=0 && invalid>=0);
    init(map,legacy,modern,height); at(isolated); assert(Crossroads_PrepareContinue());
    if(map==MAP_UNION_CAVE_3_F) {
        assert(s1.location.mapNum==MAP_NUM(MAP_UNION_CAVE_2_F));
        assert(gMapHeader.mapLayoutId==LAYOUT_HGSS_UNION_CAVE_2_F && s1.mapLayoutId==LAYOUT_HGSS_UNION_CAVE_2_F);
        assert(sUnionCaveB1FContinueMask[posIndex()]&4);
        assert(s1.location.warpId==WARP_ID_NONE && s1.location.x==WARP_ID_NONE && s1.location.y==WARP_ID_NONE);
    } else { assert(posIndex()!=isolated); assert(mask[posIndex()]&4); }
    assert(setLayoutCalls==1); unchangedData();
    // Public coordinates outside the old 28x22 layout are synthetic; they
    // test the C discriminator, not a physically possible old save.
    init(map,legacy,modern,height); at(pub); assert(Crossroads_PrepareContinue());
    if(map==MAP_UNION_CAVE_3_F) { assert(s1.location.mapNum==MAP_NUM(MAP_UNION_CAVE_2_F)); assert(sUnionCaveB1FContinueMask[posIndex()]&4); }
    else assert(posIndex()==pub);
    assert(setLayoutCalls==1); unchangedData();
    if(map==MAP_UNION_CAVE_3_F) {
        // The old B2F had no water, but a synthetic legacy Surf state must not
        // remain surfing after relocation to the public B1F dry component.
        init(map,legacy,modern,height); at(isolated); setSurf(); assert(Crossroads_PrepareContinue());
        assert(s1.location.mapNum==MAP_NUM(MAP_UNION_CAVE_2_F));
        assert(sUnionCaveB1FContinueMask[posIndex()]&4 && !SavedPlayerWasSurfing());
        assert(gObjectEvents[0].graphicsId==42); unchangedData();
    }
    init(map,modern,modern,height); at(isolated); assert(Crossroads_PrepareContinue()); assert(posIndex()==isolated); assert(!setLayoutCalls); unchangedData();
    init(map,modern,modern,height); at(water); setSurf(); assert(Crossroads_PrepareContinue()); assert(posIndex()==water); assert(SavedPlayerWasSurfing()); unchangedData();
    init(map,modern,modern,height); at(water); assert(Crossroads_PrepareContinue()); assert(mask[posIndex()]&4); assert(!SavedPlayerWasSurfing()); unchangedData();
    init(map,modern,modern,height); at(invalid); assert(Crossroads_PrepareContinue()); assert(mask[posIndex()]&4); unchangedData();
    init(map,modern,modern,height); at(pub); events.objectEventCount=1; eventObjects[0].x=pub%32; eventObjects[0].y=pub/32; assert(Crossroads_PrepareContinue()); assert(posIndex()!=pub && (mask[posIndex()]&4)); unchangedData();
    init(map,modern,modern,height); at(invalid); setSurf(); assert(Crossroads_PrepareContinue()); assert(mask[posIndex()]&4); assert(!SavedPlayerWasSurfing()); assert(gObjectEvents[0].graphicsId==42); unchangedData();
    // Wrong previous layout must not be mistaken for this map's legacy ID.
    init(map,legacy+100,modern,height); at(isolated); assert(Crossroads_PrepareContinue()); assert(posIndex()==isolated); assert(setLayoutCalls==1); unchangedData();
    // A different map in the same group must not activate cave migration.
    init(map,legacy,modern,height); at(isolated); s1.location.mapNum=MAP_NUM(MAP_AZALEA_TOWN); assert(Crossroads_PrepareContinue()); assert(posIndex()==isolated); unchangedData();
    // Unexpected current map dimensions must not index the fixed-size mask.
    init(map,modern,modern,height); layout.width=28; layout.height=22; at(0); cells[0]=0x3001; assert(Crossroads_PrepareContinue()); assert(posIndex()==0); unchangedData();
    printf("map %d: 11 actual-C fixture cases PASS\n",map);
}
static void atXY(int x, int y) {
    s1.pos.x=x; s1.pos.y=y;
    struct Coords v={x+MAP_OFFSET,y+MAP_OFFSET};
    s1.objectEvents[0].initialCoords=s1.objectEvents[0].currentCoords=s1.objectEvents[0].previousCoords=v;
    gObjectEvents[0].initialCoords=gObjectEvents[0].currentCoords=gObjectEvents[0].previousCoords=v;
}
static int isFootprint(int x,int y) { return x>=13 && x<16 && y>=12 && y<16; }
static u16 ruinsOld[40*36];
static void initRuins(int oldLayout) {
    FILE *f;
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
    f=fopen("data/layouts/HgssRuinsOfAlph/map.bin","rb"); assert(f); assert(fread(cells,2,40*36,f)==40*36); fclose(f);
    s1.location.mapGroup=MAP_GROUP(MAP_RUINS_OF_ALPH); s1.location.mapNum=MAP_NUM(MAP_RUINS_OF_ALPH);
    s1.location.warpId=-1; s1.location.x=7; s1.location.y=8;
    s1.mapLayoutId=oldLayout; layout.width=40; layout.height=36; layout.map=cells;
    gMapHeader.mapLayout=&layout; gMapHeader.mapLayoutId=LAYOUT_HGSS_RUINS_OF_ALPH;
    RUINS_EVENT_SETUP
    s1.lastHealLocation=(struct WarpData){4,5,WARP_ID_NONE,7,9};
}
static void assertRuinsState(void) {
    assert(s1.location.mapGroup==MAP_GROUP(MAP_RUINS_OF_ALPH));
    assert(s1.location.mapNum==MAP_NUM(MAP_RUINS_OF_ALPH));
    assert(s1.location.warpId==-1 && s1.location.x==7 && s1.location.y==8);
    assert(s1.lastHealLocation.mapGroup==4 && s1.lastHealLocation.mapNum==5);
    assert(s1.lastHealLocation.warpId==WARP_ID_NONE && s1.lastHealLocation.x==7 && s1.lastHealLocation.y==9);
    assert(s1.mapLayoutId==LAYOUT_HGSS_RUINS_OF_ALPH); unchangedData();
}
static void runRuins(void) {
    FILE *f=fopen("RUINS_OLD_BIN","rb"); assert(f); assert(fread(ruinsOld,2,40*36,f)==40*36); fclose(f);
    for(int y=12;y<16;y++) for(int x=13;x<16;x++) {
        initRuins(LAYOUT_RUINS_OF_ALPH); atXY(x,y);
        assert(!(ruinsOld[y*40+x]&MAPGRID_COLLISION_MASK) && ruinsOld[y*40+x]>>12==3);
        assert(Crossroads_PrepareContinue()); assert(!isFootprint(s1.pos.x,s1.pos.y));
        assert(s1.pos.x>=0 && s1.pos.x<40 && s1.pos.y>=0 && s1.pos.y<36);
        u16 tile=cells[s1.pos.y*40+s1.pos.x]; assert(!(tile&MAPGRID_COLLISION_MASK) && tile>>12==3);
        for(unsigned i=0;i<events.warpCount;i++) assert(s1.pos.x!=eventWarps[i].x || s1.pos.y!=eventWarps[i].y);
        for(unsigned i=0;i<events.objectEventCount;i++) assert(s1.pos.x!=eventObjects[i].x || s1.pos.y!=eventObjects[i].y);
        assert(s1.objectEvents[0].currentCoords.x==s1.pos.x+MAP_OFFSET);
        assert(s1.objectEvents[0].currentCoords.y==s1.pos.y+MAP_OFFSET);
        assert(setLayoutCalls==1); assertRuinsState();
    }
    // An actually unchanged dry cell in the old public area keeps its position.
    initRuins(LAYOUT_RUINS_OF_ALPH); int open=-1;
    for(int i=0;i<40*36;i++) if(!isFootprint(i%40,i/40) && ruinsOld[i]==cells[i] && !(cells[i]&MAPGRID_COLLISION_MASK) && cells[i]>>12==3 && !(i%40==23 && i/40==21)) {open=i;break;}
    assert(open>=0); atXY(open%40,open/40); assert(Crossroads_PrepareContinue()); assert(s1.pos.x==open%40 && s1.pos.y==open/40); assert(setLayoutCalls==1); assertRuinsState();
    // A normal new-layout save on the same safe ground remains exactly there.
    initRuins(LAYOUT_HGSS_RUINS_OF_ALPH); atXY(open%40,open/40); assert(Crossroads_PrepareContinue()); assert(s1.pos.x==open%40 && s1.pos.y==open/40); assert(!setLayoutCalls); assertRuinsState();
    // Synthetic save on the new door tile checks the new-layout discriminator;
    // this is not proof that the game can normally save while on a warp.
    initRuins(LAYOUT_HGSS_RUINS_OF_ALPH); atXY(14,15); assert(!(cells[15*40+14]&MAPGRID_COLLISION_MASK));
    assert(Crossroads_PrepareContinue()); assert(s1.pos.x==14 && s1.pos.y==15); assert(!setLayoutCalls); assertRuinsState();
    // Same coordinates and layout on another map must not activate Ruins migration.
    initRuins(LAYOUT_RUINS_OF_ALPH); s1.location.mapNum=MAP_NUM(MAP_AZALEA_TOWN); atXY(14,15);
    assert(Crossroads_PrepareContinue()); assert(s1.pos.x==14 && s1.pos.y==15); assert(setLayoutCalls==1); unchangedData();
    puts("Ruins: 12 legacy facade cells + 4 unchanged/new/wrong-map controls PASS");
}
// Exercise the actual linked Continue function with generated expanded Hall
// geometry/mask and the immutable legacy floor, not only mock coordinates.
static u16 oldHall[29*32];
static void initHall(int savedLayout) {
    FILE *f;
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
    f=fopen("data/layouts/HgssRuinsHallExpanded/map.bin","rb"); assert(f);
    assert(fread(cells,2,32*64,f)==32*64); fclose(f);
    s1.location.mapGroup=MAP_GROUP(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL);
    s1.location.mapNum=MAP_NUM(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL);
    s1.location.warpId=-1; s1.location.x=7; s1.location.y=8;
    s1.mapLayoutId=savedLayout; layout.width=32; layout.height=64; layout.map=cells;
    gMapHeader.mapLayout=&layout; gMapHeader.mapLayoutId=LAYOUT_HGSS_RUINS_HALL_EXPANDED;
    HALL_EVENT_SETUP
    s1.lastHealLocation=(struct WarpData){4,5,WARP_ID_NONE,7,9};
}
static void assertHallState(void) {
    assert(s1.location.mapGroup==MAP_GROUP(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL));
    assert(s1.location.mapNum==MAP_NUM(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL));
    assert(s1.location.warpId==-1 && s1.location.x==7 && s1.location.y==8);
    assert(s1.lastHealLocation.mapGroup==4 && s1.lastHealLocation.mapNum==5);
    assert(s1.lastHealLocation.warpId==WARP_ID_NONE && s1.lastHealLocation.x==7 && s1.lastHealLocation.y==9);
    assert(s1.mapLayoutId==LAYOUT_HGSS_RUINS_HALL_EXPANDED); unchangedData();
}
static void runHall(void) {
    FILE *f=fopen("HALL_OLD_BIN","rb"); assert(f); assert(fread(oldHall,2,29*32,f)==29*32); fclose(f);
    int oldOpen=0, oldSafe=0, oldRelocated=0;
    for(int y=0;y<32;y++) for(int x=0;x<29;x++) {
        if((oldHall[y*29+x]&MAPGRID_COLLISION_MASK) || oldHall[y*29+x]>>12!=3) continue;
        initHall(LAYOUT_RUINS_OF_ALPH_UNDERGROUND_HALL); atXY(x,y);
        int safe=sRuinsExpandedHallContinueMask[y*32+x]&4;
        assert(Crossroads_PrepareContinue()); oldOpen++;
        int to=s1.pos.y*32+s1.pos.x;
        assert(sRuinsExpandedHallContinueMask[to]&4);
        if(safe) {assert(s1.pos.x==x && s1.pos.y==y); oldSafe++;}
        else {assert(s1.pos.x!=x || s1.pos.y!=y); oldRelocated++;}
        assert(s1.objectEvents[0].currentCoords.x==s1.pos.x+MAP_OFFSET);
        assert(s1.objectEvents[0].currentCoords.y==s1.pos.y+MAP_OFFSET);
        assert(gObjectEvents[0].currentCoords.x==s1.pos.x+MAP_OFFSET);
        assert(gObjectEvents[0].currentCoords.y==s1.pos.y+MAP_OFFSET);
        assert(setLayoutCalls==1); assertHallState();
    }
    assert(oldOpen && oldSafe && oldRelocated);
    int safe=-1; for(int i=0;i<32*64;i++) if(sRuinsExpandedHallContinueMask[i]&4) {safe=i;break;}
    assert(safe>=0);
    initHall(LAYOUT_HGSS_RUINS_HALL_EXPANDED); atXY(safe%32,safe/32);
    assert(Crossroads_PrepareContinue()); assert(s1.pos.x==safe%32 && s1.pos.y==safe/32); assert(!setLayoutCalls); assertHallState();
    // A synthetic legacy Surf save must become a dry walking avatar.
    initHall(LAYOUT_RUINS_OF_ALPH_UNDERGROUND_HALL); atXY(safe%32,safe/32); setSurf();
    assert(Crossroads_PrepareContinue()); assert(sRuinsExpandedHallContinueMask[s1.pos.y*32+s1.pos.x]&4);
    assert(!SavedPlayerWasSurfing() && gObjectEvents[0].graphicsId==42); assertHallState();
    // A passable non-mask coordinate checks that new and wrong-old IDs do not
    // inherit the stricter legacy public-component restriction. Synthetic case;
    // visual safety of any real saved position still needs emulator testing.
    initHall(LAYOUT_HGSS_RUINS_HALL_EXPANDED);
    int nonguarded=-1;
    for(int i=0;i<32*64;i++) {
        if(sRuinsExpandedHallContinueMask[i] || (cells[i]&MAPGRID_COLLISION_MASK) || (cells[i]>>12)!=3) continue;
        int occupied=0;
        for(unsigned j=0;j<events.objectEventCount;j++) if(eventObjects[j].x==i%32 && eventObjects[j].y==i/32) occupied=1;
        if(!occupied) {nonguarded=i;break;}
    }
    assert(nonguarded>=0); atXY(nonguarded%32,nonguarded/32);
    assert(Crossroads_PrepareContinue()); assert(s1.pos.x==nonguarded%32 && s1.pos.y==nonguarded/32); assert(!setLayoutCalls); assertHallState();
    initHall(LAYOUT_HGSS_RUINS_HALL_EXPANDED+100); atXY(nonguarded%32,nonguarded/32);
    assert(Crossroads_PrepareContinue()); assert(s1.pos.x==nonguarded%32 && s1.pos.y==nonguarded/32); assert(setLayoutCalls==1); assertHallState();
    // Even an old hall ID cannot trigger the migration on another map.
    initHall(LAYOUT_RUINS_OF_ALPH_UNDERGROUND_HALL); s1.location.mapNum=MAP_NUM(MAP_AZALEA_TOWN);
    assert(!NeedsLegacyRuinsExpandedHallRelocation(TRUE,nonguarded%32,nonguarded/32));
    // Wrong dimensions must not read beyond the fixed-size Hall mask.
    initHall(LAYOUT_HGSS_RUINS_HALL_EXPANDED); layout.width=29; layout.height=32;
    assert(GetRuinsExpandedHallContinueMask()==NULL);
    printf("Ruins Hall: %d legacy open cells (%d unchanged, %d relocated) + modern/Surf/ID/dimensions controls PASS\n",oldOpen,oldSafe,oldRelocated);
}
// Drive the game's actual relocation on every ordinary floor/threshold of the
// prior 13x15 foyer using the same map ID and layout ID as an existing save.
static void runFoyer(void) {
    enum { W = 13, H = 15 };
    u16 old[W*H];
    FILE *f = fopen("FOYER_OLD_BIN", "rb");
    assert(f && fread(old, sizeof(u16), W*H, f) == W*H);
    fclose(f);
    int kept = 0, moved = 0;
    for (int i = 0; i < W*H; i++) {
        if (old[i] & MAPGRID_COLLISION_MASK) continue;
        init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
        f = fopen("data/layouts/RuinsOfAlph_HallEntrance/map.bin", "rb");
        assert(f && fread(cells, sizeof(u16), W*H, f) == W*H);
        fclose(f);
        s1.location.mapGroup = MAP_GROUP(MAP_RUINS_OF_ALPH_HALL_ENTRANCE);
        s1.location.mapNum = MAP_NUM(MAP_RUINS_OF_ALPH_HALL_ENTRANCE);
        s1.mapLayoutId = gMapHeader.mapLayoutId = LAYOUT_RUINS_OF_ALPH_HALL_ENTRANCE;
        layout.width = W; layout.height = H;
        events.warpCount = 3; events.objectEventCount = 0;
        eventWarps[0] = (struct Event){6,13};
        eventWarps[1] = (struct Event){6,7};
        eventWarps[2] = (struct Event){7,7};
        atXY(i%W, i/W);
        assert(Crossroads_PrepareContinue());
        assert(s1.pos.x >= 0 && s1.pos.x < W && s1.pos.y >= 0 && s1.pos.y < H);
        if (cells[i] & MAPGRID_COLLISION_MASK) {
            assert(IsClearContinueTile(s1.pos.x,s1.pos.y));
            moved++;
        } else {
            assert(s1.pos.x == i%W && s1.pos.y == i/W);
            kept++;
        }
        assert(!setLayoutCalls);
        unchangedData();
    }
    assert(kept && moved);
    printf("Ruins foyer: %d old clear positions kept, %d safely relocated PASS\n",kept,moved);
}
static void initRoute(void) {
    FILE *f;
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
    f=fopen("data/layouts/JohtoRoute33/map.bin","rb"); assert(f); assert(fread(cells,2,32*32,f)==32*32); fclose(f);
    s1.location.mapGroup=MAP_GROUP(MAP_JOHTO_ROUTE33); s1.location.mapNum=MAP_NUM(MAP_JOHTO_ROUTE33);
    s1.mapLayoutId=gMapHeader.mapLayoutId; layout.width=32; layout.height=32; layout.isFrlg=0;
    events.warpCount=1; eventWarps[0]=(struct Event){19,13};
    events.objectEventCount=1; eventObjects[0]=(struct ObjectEventTemplate){.x=21,.y=25,.localId=1,.graphicsId=OBJ_EVENT_GFX_WOMAN_3,.movementType=MOVEMENT_TYPE_FACE_DOWN};
    mockBehavior=0;
}
static void initOldRouteResident(void) {
    struct ObjectEvent *save=&s1.objectEvents[1], *live=&gObjectEvents[1];
    memset(save,0,sizeof(*save)); memset(live,0,sizeof(*live));
    save->active=live->active=1; save->localId=live->localId=1;
    save->mapGroup=live->mapGroup=MAP_GROUP(MAP_JOHTO_ROUTE33);
    save->mapNum=live->mapNum=MAP_NUM(MAP_JOHTO_ROUTE33);
    save->movementType=live->movementType=MOVEMENT_TYPE_FACE_DOWN;
    save->spriteId=127; save->graphicsId=OBJ_EVENT_GFX_WOMAN_3<<8; live->graphicsId=OBJ_EVENT_GFX_WOMAN_3;
    struct Coords old={19+MAP_OFFSET,15+MAP_OFFSET};
    save->initialCoords=save->currentCoords=save->previousCoords=old;
    live->initialCoords=live->currentCoords=live->previousCoords=old;
}
static void runRoute(void) {
    initRoute(); initOldRouteResident(); MigrateStationaryRouteResident();
    assert(s1.objectEvents[1].currentCoords.x==21+MAP_OFFSET && s1.objectEvents[1].currentCoords.y==25+MAP_OFFSET);
    assert(gObjectEvents[1].previousCoords.x==21+MAP_OFFSET && gObjectEvents[1].previousCoords.y==25+MAP_OFFSET);
    assert(s1.objectEvents[1].graphicsId==(OBJ_EVENT_GFX_WOMAN_3<<8)); unchangedData();
    initRoute(); initOldRouteResident();
    int safe=-1; for(int i=0;i<32*32;i++) if((cells[i]&0xfc00)==0x3000 && !(i%32==19 && i/32==13) && !(i%32==21 && i/32==25)) {safe=i;break;}
    assert(safe>=0); atXY(safe%32,safe/32); assert(Crossroads_PrepareContinue());
    assert(s1.pos.x==safe%32 && s1.pos.y==safe/32);
    assert(s1.objectEvents[1].currentCoords.x==21+MAP_OFFSET && gObjectEvents[1].currentCoords.y==25+MAP_OFFSET); unchangedData();
    initRoute(); initOldRouteResident(); gObjectEvents[1].currentCoords.x++; MigrateStationaryRouteResident();
    assert(s1.objectEvents[1].currentCoords.x==19+MAP_OFFSET && gObjectEvents[1].currentCoords.x==20+MAP_OFFSET);
    initRoute(); initOldRouteResident(); eventObjects[0].x++; MigrateStationaryRouteResident();
    assert(s1.objectEvents[1].currentCoords.x==19+MAP_OFFSET && gObjectEvents[1].currentCoords.x==19+MAP_OFFSET);
    initRoute(); initOldRouteResident(); s1.location.mapNum=MAP_NUM(MAP_AZALEA_TOWN); MigrateStationaryRouteResident();
    assert(s1.objectEvents[1].currentCoords.x==19+MAP_OFFSET && gObjectEvents[1].currentCoords.x==19+MAP_OFFSET);
    initRoute(); cells[10*32+10]=0x3001; assert(!NeedsRebuiltMapRelocation(10,10));
    cells[10*32+10]=0x4001; assert(NeedsRebuiltMapRelocation(10,10));
    cells[10*32+10]=0x1001; assert(NeedsRebuiltMapRelocation(10,10));
    setSurf(); mockBehavior=0x15; assert(!NeedsRebuiltMapRelocation(10,10));
    mockBehavior=0; assert(NeedsRebuiltMapRelocation(10,10));
    cells[13*32+19]=0x3001; assert(NeedsRebuiltMapRelocation(19,13));
    s1.location.mapNum=MAP_NUM(MAP_AZALEA_TOWN); assert(!NeedsRebuiltMapRelocation(19,13));
    initRoute(); layout.height=24; cells[10*32+10]=0x4001; assert(!NeedsRebuiltMapRelocation(10,10));
    puts("Route33: resident migration and terrain/warp/Surf discriminator fixtures PASS");
}
static void runRoute30(void) {
    u16 oldCells[28 * 44];
    FILE *f = fopen("data/layouts/JohtoRoute30/map.bin", "rb");
    assert(f && fread(oldCells,2,28*44,f)==28*44); fclose(f);
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
    f=fopen("data/layouts/HgssRoute30/map.bin","rb");
    assert(f && fread(cells,2,32*96,f)==32*96); fclose(f);
    s1.location.mapNum=MAP_NUM(MAP_JOHTO_ROUTE30);
    gMapHeader.mapLayoutId=LAYOUT_HGSS_ROUTE30;
    events.warpCount=2; eventWarps[0]=(struct Event){11,67}; eventWarps[1]=(struct Event){24,6};
    events.objectEventCount=1;
    eventObjects[0]=(struct ObjectEventTemplate){.x=4,.y=18,.localId=1,.graphicsId=OBJ_EVENT_GFX_WOMAN_3,.movementType=MOVEMENT_TYPE_FACE_DOWN};
    int retained=0, moved=0;
    for (int i=0;i<28*44;i++) {
        if (oldCells[i] & MAPGRID_COLLISION_MASK) continue;
        atXY(i%28,i/28); s1.mapLayoutId=LAYOUT_JOHTO_ROUTE30;
        int saved=posIndex();
        assert(Crossroads_PrepareContinue());
        assert(s1.mapLayoutId==LAYOUT_HGSS_ROUTE30 && (sRoute30Continue[posIndex()] & 4));
        if (sRoute30Continue[saved] & 4) { assert(posIndex()==saved); retained++; }
        else { assert(posIndex()!=saved); moved++; }
        unchangedData();
    }
    assert(moved && retained);
    initOldRouteResident();
    struct ObjectEvent *save=&s1.objectEvents[1], *live=&gObjectEvents[1];
    save->mapNum=live->mapNum=MAP_NUM(MAP_JOHTO_ROUTE30);
    struct Coords before={17+MAP_OFFSET,25+MAP_OFFSET};
    save->initialCoords=save->currentCoords=save->previousCoords=before;
    live->initialCoords=live->currentCoords=live->previousCoords=before;
    s1.mapLayoutId=LAYOUT_JOHTO_ROUTE30;
    assert(Crossroads_PrepareContinue());
    assert(save->currentCoords.x==4+MAP_OFFSET && live->currentCoords.y==18+MAP_OFFSET);
    atXY(20,70); setSurf(); int water=posIndex(); assert(sRoute30Continue[water]&2);
    assert(Crossroads_PrepareContinue() && posIndex()==water);
    unchangedData();
    printf("Route30: %d legacy dry saves retained, %d relocated, old resident and modern Surf save PASS\n",retained,moved);
}
static int runCherrygrove(int map,int previous,int current,const char *oldName,int oldW,int oldH,
                         const char *newName,int w,int h) {
    char file[128]; u16 oldCells[48*44];
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96);
    s1.location.mapGroup=MAP_GROUP(map);s1.location.mapNum=MAP_NUM(map);
    s1.mapLayoutId=previous;gMapHeader.mapLayoutId=current;layout.width=w;layout.height=h;
    snprintf(file,sizeof(file),"data/layouts/%s/map.bin",oldName);
    FILE *f=fopen(file,"rb");assert(f && fread(oldCells,2,oldW*oldH,f)==(size_t)(oldW*oldH));fclose(f);
    snprintf(file,sizeof(file),"data/layouts/%s/map.bin",newName);
    f=fopen(file,"rb");assert(f && fread(cells,2,w*h,f)==(size_t)(w*h));fclose(f);
    const u8 *mask=GetCherrygroveContinueMask();assert(mask);
    assert(IsLegacyCherrygrove(mask));
    int count=0, moved=0;
    for(int i=0;i<oldW*oldH;i++) {
        if ((oldCells[i]&MAPGRID_COLLISION_MASK) || oldCells[i]>>12!=3)continue;
        int x=i%oldW,y=i/oldW;
        atXY(x,y);s1.mapLayoutId=previous;
        assert(Crossroads_PrepareContinue());
        assert(s1.pos.x>=0 && s1.pos.y>=0 && s1.pos.x<w && s1.pos.y<h);
        assert(mask[s1.pos.y*w+s1.pos.x]&4);
        if(s1.pos.x==x && s1.pos.y==y)assert(mask[y*w+x]&4);else moved++;
        unchangedData();count++;
    }
    if (map==MAP_CHERRYGROVE_CITY) {
        atXY(20,20);setSurf();s1.mapLayoutId=current;
        assert(mask[20*w+20]&2);assert(Crossroads_PrepareContinue());
        assert(s1.pos.x==20 && s1.pos.y==20);unchangedData();
    }
    printf("%s: %d real prior dry cells, %d relocated safely\n",newName,count,moved);
    return count;
}

static void runRoute37(void) {
    u16 old[28*40];
    FILE *f=fopen("data/layouts/JohtoRoute37/map.bin","rb");
    assert(f && fread(old,2,28*40,f)==28*40); fclose(f);
    init(MAP_UNION_CAVE_1_F,LAYOUT_JOHTO_ROUTE37,LAYOUT_HGSS_JOHTO_ROUTE37,96);
    f=fopen("data/layouts/HgssJohtoRoute37/map.bin","rb");
    assert(f && fread(cells,2,39*39,f)==39*39); fclose(f);
    layout.width=39; layout.height=39;
    s1.location.mapNum=MAP_NUM(MAP_JOHTO_ROUTE37);
    s1.location.mapGroup=MAP_GROUP(MAP_JOHTO_ROUTE37);
    ROUTE37_OCCUPANTS
    int kept=0, moved=0;
    for (int i=0;i<28*40;i++) {
        if (old[i] & MAPGRID_COLLISION_MASK) continue;
        int x=i%28, y=i/28, occupied=0;
        for (u32 j=0;j<events.objectEventCount;j++)
            occupied |= eventObjects[j].x==x && eventObjects[j].y==y;
        int valid=y<39 && !occupied && !(cells[y*39+x]&MAPGRID_COLLISION_MASK);
        s1.mapLayoutId=LAYOUT_JOHTO_ROUTE37;
        atXY(x,y);
        assert(Crossroads_PrepareContinue() && s1.mapLayoutId==LAYOUT_HGSS_JOHTO_ROUTE37);
        int nx=s1.pos.x, ny=s1.pos.y;
        assert(nx>=0 && nx<39 && ny>=0 && ny<39 && !(cells[ny*39+nx]&MAPGRID_COLLISION_MASK));
        for (u32 j=0;j<events.objectEventCount;j++) assert(nx!=eventObjects[j].x || ny!=eventObjects[j].y);
        assert((nx==x && ny==y)==valid);
        assert(gObjectEvents[0].currentCoords.x==nx+MAP_OFFSET && s1.objectEvents[0].currentCoords.y==ny+MAP_OFFSET);
        assert(Crossroads_PrepareContinue() && s1.pos.x==nx && s1.pos.y==ny);
        unchangedData();
        if (valid) kept++; else moved++;
    }
    assert(kept+moved==831 && moved>0 && kept>0);
    printf("Route37: %d legacy coordinates retained, %d relocated, second Continue and save preservation PASS\n",kept,moved);
}
static void runAlphWorld(void) {
    const int oldLayouts[] = {LAYOUT_RUINS_OF_ALPH, LAYOUT_HGSS_RUINS_OF_ALPH};
    const char *oldFiles[] = {"RUINS_OLD_BIN", "data/layouts/HgssRuinsOfAlph/map.bin"};
    int moved = 0, kept = 0;
    for (int bank = 0; bank < 2; ++bank) {
        u16 oldCells[40 * 36];
        FILE *f = fopen(oldFiles[bank], "rb");
        assert(f && fread(oldCells, 2, 40 * 36, f) == 40 * 36); fclose(f);
        initRuins(oldLayouts[bank]);
        f = fopen("data/layouts/HgssRuinsAlphWorld/map.bin", "rb");
        assert(f && fread(cells, 2, 40 * 64, f) == 40 * 64); fclose(f);
        layout.height = 64; gMapHeader.mapLayoutId = LAYOUT_HGSS_RUINS_ALPH_WORLD; events.warpCount = 0;
        events.objectEventCount = 1; eventObjects[0] = (struct ObjectEventTemplate){.x = 19, .y = 28};
        for (int i = 0; i < 40 * 36; ++i) {
            if (oldCells[i] & MAPGRID_COLLISION_MASK) continue;
            atXY(i % 40, i / 40); s1.mapLayoutId = oldLayouts[bank];
            assert(Crossroads_PrepareContinue());
            int result = 40 * s1.pos.y + s1.pos.x;
            assert(s1.mapLayoutId == LAYOUT_HGSS_RUINS_ALPH_WORLD);
            assert(sAlphWorldContinue[result] & UNION_CONTINUE_FALLBACK);
            if (sAlphWorldContinue[i] & UNION_CONTINUE_FALLBACK) { assert(result == i); ++kept; }
            else { assert(result != i); ++moved; }
            unchangedData();
        }
    }
    int water = -1, isolated = -1;
    for (int i=0; i < 40 * 64; ++i) {
        if (sAlphWorldContinue[i] == UNION_CONTINUE_SURF) water=i;
        if (sAlphWorldContinue[i] == UNION_CONTINUE_DRY) isolated=i;
    }
    assert(kept > 0 && moved > 0 && isolated >= 0 && water >= 0);
    atXY(isolated % 40, isolated / 40);
    assert(Crossroads_PrepareContinue() && s1.pos.x == isolated % 40 && s1.pos.y == isolated / 40);
    atXY(water % 40, water / 40); setSurf();
    assert(Crossroads_PrepareContinue() && s1.pos.x == water % 40 && s1.pos.y == water / 40 && SavedPlayerWasSurfing());
    unchangedData();
    printf("Public HGSS Ruins: %d old dry saves kept, %d safely moved; current Surf and isolated ground stay valid.\n", kept, moved);
}

int main(void) {
    runAlphWorld();
    assert(runCherrygrove(MAP_CHERRYGROVE_CITY,LAYOUT_CHERRYGROVE_CITY,LAYOUT_HGSS_CHERRYGROVE,
        "CherrygroveCity",48,44,"HgssCherrygrove",64,32)>0);
    assert(runCherrygrove(MAP_CHERRYGROVE_CITY_POKEMON_CENTER_1_F,LAYOUT_OLIVINE_POKEMON_CENTER_1F,LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_1F,
        "OlivinePokemonCenter_1F",14,9,"EcruteakCity_PokemonCenter_1F",17,21)>0);
    assert(runCherrygrove(MAP_CHERRYGROVE_CITY_MART,LAYOUT_MART,LAYOUT_HGSS_ECRUTEAKCITY_MART,
        "Mart",11,8,"EcruteakCity_Mart",14,13)>0);
    runRoute37();
    runRoute30();
    runRoute();
    initRoute();
    s1.location.mapGroup=MAP_GROUP(MAP_JOHTO_ROUTE31); s1.location.mapNum=MAP_NUM(MAP_JOHTO_ROUTE31);
    layout.width=64; layout.height=32;
    FILE *route31=fopen("data/layouts/JohtoRoute31/map.bin","rb");
    assert(route31 && fread(cells,2,64*32,route31)==64*32); fclose(route31);
    eventWarps[0]=(struct Event){53,13};
    atXY(26,10); assert(Crossroads_PrepareContinue()); assert(s1.pos.x!=26 || s1.pos.y!=10);
    assert(IsClearContinueTile(s1.pos.x,s1.pos.y)); unchangedData();
    atXY(25,10); assert(Crossroads_PrepareContinue()); assert(s1.pos.x!=25 || s1.pos.y!=10);
    assert(IsClearContinueTile(s1.pos.x,s1.pos.y)); unchangedData();
    atXY(12,14); assert(Crossroads_PrepareContinue()); assert(s1.pos.x==12 && s1.pos.y==14); unchangedData();
    atXY(53,13); assert(Crossroads_PrepareContinue()); assert(s1.pos.x!=53 || s1.pos.y!=13);
    atXY(26,10); setSurf(); mockBehavior=0x10; assert(Crossroads_PrepareContinue()); assert(s1.pos.x==26 && s1.pos.y==10);
    runRuins();
    runHall();
    runFoyer();
    run(MAP_UNION_CAVE_1_F,LAYOUT_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96,sUnionCave1FContinueMask);
    run(MAP_UNION_CAVE_2_F,LAYOUT_UNION_CAVE_2_F,LAYOUT_HGSS_UNION_CAVE_2_F,64,sUnionCaveB1FContinueMask);
    run(MAP_UNION_CAVE_3_F,LAYOUT_UNION_CAVE_3_F,LAYOUT_HGSS_UNION_CAVE_3_F,96,sUnionCaveB2FContinueMask);
    init(MAP_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,LAYOUT_HGSS_UNION_CAVE_1_F,96); s1.location.mapGroup=0; at(0); assert(!Crossroads_PrepareContinue()); assert(!setLayoutCalls); unchangedData();
    puts("PASS: wrong-group control; actual C logic, mock engine and generated map/masks only; not emulator verification."); return 0;
}
'''
with tempfile.TemporaryDirectory(prefix='union-continue-test-') as tmp:
    cfile = Path(tmp) / 'fixture.c'
    exe = Path(tmp) / 'fixture'
    # The published kiln checkpoint is the immutable pre-reconstruction map.
    old = subprocess.check_output(['git', 'show', 'b4d14a260b:data/layouts/RuinsOfAlph/map.bin'], cwd=R)
    assert len(old) == 40 * 36 * 2
    oldfile = Path(tmp) / 'ruins-old.bin'
    oldfile.write_bytes(old)
    # Independently regenerate the public facade from the immutable B2 map;
    # compare its entire generated plane rather than trusting current layout ID.
    from stage_hgss_ruins_facade import stage
    old_map = json.loads(subprocess.check_output(['git', 'show', 'b4d14a260b:data/maps/RuinsOfAlph/map.json'], cwd=R))
    old_border = subprocess.check_output(['git', 'show', 'b4d14a260b:data/layouts/RuinsOfAlph/border.bin'], cwd=R)
    unpack = lambda b: list(struct.unpack(f'<{len(b)//2}H', b))
    staged_writes = {}
    staged_map, plane, footprint = stage(lambda p, b: staged_writes.__setitem__(p, b), old_map, unpack(old), unpack(old_border), research=True)
    # The installed Route 36 gate updates the already-authored forecourt
    # geometry and adds both of its physical leaves before the final map write.
    from build_hgss_route36 import install_ruins as stage_north_gate
    stage_north_gate(staged_map, plane, dict(width=40, height=36))
    assert len(footprint) == 12
    from validate_alph_public import validate
    assert (R / 'data/layouts/HgssRuinsOfAlph/map.bin').read_bytes() == struct.pack(f'<{len(plane)}H', *plane)
    current = json.loads((R / 'data/maps/RuinsOfAlph/map.json').read_text())
    validate(current)
    # Exercise the old 40×36 layout against its own historical warp coordinates.
    ruins = staged_map
    assert len(ruins['warp_events']) == 9 and len(ruins['object_events']) <= 4
    setup = f"events.warpCount={len(ruins['warp_events'])}; events.objectEventCount={len(ruins['object_events'])};"
    for array, group, typename in [('eventWarps', 'warp_events', 'Event'), ('eventObjects', 'object_events', 'ObjectEventTemplate')]:
        for i, event in enumerate(ruins[group]):
            setup += f"{array}[{i}]=(struct {typename}){{.x={event['x']},.y={event['y']}}};"
    old_hall = subprocess.check_output(['git', 'show', '1752f15e53:data/layouts/RuinsOfAlph_UndergroundHall/map.bin'], cwd=R)
    assert len(old_hall) == 29 * 32 * 2
    old_hall_file = Path(tmp) / 'hall-old.bin'
    old_hall_file.write_bytes(old_hall)
    hall = json.loads((R / 'data/maps/RuinsOfAlph_UndergroundHall/map.json').read_text())
    assert hall['layout'] == 'LAYOUT_HGSS_RUINS_HALL_EXPANDED'
    assert len(hall['warp_events']) <= 8 and len(hall['object_events']) <= 4
    hall_setup = f"events.warpCount={len(hall['warp_events'])}; events.objectEventCount={len(hall['object_events'])};"
    for array, group, typename in [('eventWarps', 'warp_events', 'Event'), ('eventObjects', 'object_events', 'ObjectEventTemplate')]:
        for i, event in enumerate(hall[group]):
            hall_setup += f"{array}[{i}]=(struct {typename}){{.x={event['x']},.y={event['y']}}};"
    fixture = (harness.replace('RUINS_OLD_BIN', str(oldfile)).replace('RUINS_EVENT_SETUP', setup)
               .replace('HALL_OLD_BIN', str(old_hall_file)).replace('HALL_EVENT_SETUP', hall_setup))
    old_foyer_file = Path(tmp) / 'foyer-old.bin'
    old_foyer_file.write_bytes(subprocess.check_output(
        ['git','show','0f21925149:data/layouts/RuinsOfAlph_HallEntrance/map.bin'], cwd=R))
    fixture = fixture.replace('FOYER_OLD_BIN', str(old_foyer_file))
    route37 = json.loads((R/'data/maps/JohtoRoute37/map.json').read_text())['object_events']
    assert len(route37) <= 16
    route37_events = [f'events.objectEventCount={len(route37)};']
    route37_events.extend(f'eventObjects[{i}]=(struct ObjectEventTemplate){{.x={e["x"]},.y={e["y"]}}};'
                          for i,e in enumerate(route37))
    fixture = fixture.replace('ROUTE37_OCCUPANTS','\n'.join(route37_events))
    cfile.write_text(defines + prelude + source + fixture)
    subprocess.run(['cc','-std=c11','-Wall','-Werror','-O2',str(cfile),'-o',str(exe)], check=True)
    subprocess.run([str(exe)], cwd=R, check=True)
