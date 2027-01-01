#!/usr/bin/env python3
"""Exercise the production Route 32 Continue and warp functions with generated map data on the host."""
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def embed(values):
    return "{" + ",".join(map(str, values)) + "}"


def checked_function(source, name):
    return re.search(r"^(?:static )?void " + name + r"\([^\n]*\)\n\{.*?^\}", source, re.M | re.S)[0]


def fixture(temporary):
    migration = (ROOT / "src/crossroads_route32_continue.c").read_text()
    migration = re.sub(r'^#include .*\n', '', migration, flags=re.M)
    migration = re.sub(r'INCBIN_U8\("([^"]+)"\)', lambda m: embed((ROOT / m[1]).read_bytes()), migration)
    overworld = (ROOT / "src/overworld.c").read_text()
    callback = checked_function(overworld, "CB2_ContinueSavedGame")
    assert (
        "LoadSaveblockMapHeader();\n"
        "    BlackLedgerFrontier_RecoverAfterLoad();\n"
        "    Crossroads_MigrateRoute32Continue();\n"
        "    Crossroads_MigrateNewBarkResidents();\n"
        "    crossroadsMap = Crossroads_PrepareContinue();"
    ) in callback
    warps = "\n".join(checked_function(overworld, name) for name in [
        "SetWarpData", "SetWarpDestination", "SetDynamicWarpWithCoords", "SetLastHealLocationWarp",
        "SetEscapeWarp", "SetWarpDestinationToEscapeWarp", "SetWarpDestinationToHealLocation",
    ])
    route = json.loads((ROOT / "data/maps/JohtoRoute32/map.json").read_text())
    current = (ROOT / "data/layouts/HgssJohtoRoute32/map.bin").read_bytes()
    old = (ROOT / "data/layouts/JohtoRoute32/map.bin").read_bytes()
    resident = route["object_events"][0]
    heal = next(entry for entry in json.loads((ROOT / "src/data/heal_locations.json").read_text())["heal_locations"]
                if entry["id"] == "HEAL_LOCATION_JOHTO_ROUTE32")
    assert route["warp_events"][0]["dest_map"] == "MAP_UNION_CAVE_1_F"
    assert (route["warp_events"][0]["x"], route["warp_events"][0]["y"]) == (14,149)
    assert (heal["x"], heal["y"]) == (20,138)
    assert resident["graphics_id"] == "OBJ_EVENT_GFX_WOMAN_3" and resident["movement_type"] == "MOVEMENT_TYPE_FACE_DOWN"
    data = (f"static const u16 oldMap[] = {embed(struct.unpack('<1792H', old))};\n"
            f"static const u16 newMap[] = {embed(struct.unpack('<5344H', current))};\n"
            f"static const struct ObjectEventTemplate residentTemplate = {{.localId=1,.x={resident['x']},"
            f".y={resident['y']},.elevation={resident['elevation']},.graphicsId=OBJ_EVENT_GFX_WOMAN_3,"
            ".movementType=MOVEMENT_TYPE_FACE_DOWN};\n"
            f"static const struct HealLocation center = {{1,2,{heal['x']},{heal['y']}}};\n")
    source = temporary / "route32.c"
    source.write_text(PRELUDE + data + ENGINE + migration + warps + TEST)
    executable = temporary / "route32"
    subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
                    str(source), "-o", str(executable)], check=True)
    subprocess.run([executable], check=True)


PRELUDE = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef int8_t s8;
typedef uint16_t u16;
typedef int16_t s16;
typedef uint32_t u32;
typedef int32_t s32;
typedef u32 bool32;
#define TRUE 1
#define FALSE 0
#define MAP_JOHTO_ROUTE32 0x0102
#define MAP_GROUP(m) ((m) >> 8)
#define MAP_NUM(m) ((m) & 255)
#define MAP_OFFSET 7
#define WARP_ID_NONE (-1)
#define LAYOUT_JOHTO_ROUTE32 1
#define LAYOUT_HGSS_JOHTO_ROUTE32 2
#define PLAYER_AVATAR_STATE_NORMAL 0
#define OBJ_EVENT_GFX_JOE_SURFING 0x3f06
#define OBJ_EVENT_GFX_BRENDAN_SURFING 10
#define OBJ_EVENT_GFX_MAY_SURFING 11
#define OBJ_EVENT_GFX_WOMAN_3 34
#define MOVEMENT_TYPE_FACE_DOWN 8
#define OBJECT_EVENTS_COUNT 16
struct Coords16 { s16 x, y; };
struct ObjectEvent {
    u8 active, isPlayer, localId, mapGroup, mapNum, movementType, currentElevation, previousElevation, spriteId;
    u16 graphicsId;
    struct Coords16 initialCoords, currentCoords, previousCoords;
};
struct ObjectEventTemplate { u8 localId, movementType, elevation; u16 graphicsId; s16 x, y; };
struct MapLayout { s32 width, height; const u16 *map; };
struct MapEvents { u8 objectEventCount; const struct ObjectEventTemplate *objectEvents; };
struct WarpData { s8 mapGroup, mapNum, warpId; s16 x, y; };
struct HealLocation { s8 mapGroup, mapNum; u16 x, y; };
struct Save1 {
    struct Coords16 pos;
    struct ObjectEvent objectEvents[OBJECT_EVENTS_COUNT];
    struct WarpData location, escapeWarp, dynamicWarp, lastHealLocation;
    u16 mapLayoutId;
    u8 untouched[128];
};
"""
ENGINE = r"""
static struct Save1 save, *gSaveBlock1Ptr = &save;
static struct { u8 playerGender; } secondary, *gSaveBlock2Ptr = &secondary;
static struct ObjectEvent gObjectEvents[OBJECT_EVENTS_COUNT];
static struct MapLayout layout;
static struct MapEvents events;
static struct { u16 mapLayoutId; struct MapEvents *events; } gMapHeader;
static struct WarpData sWarpDestination;
static int layoutWrites;
static const struct MapLayout *GetMapLayout(u16 id) {
    assert(id == LAYOUT_HGSS_JOHTO_ROUTE32);
    return &layout;
}
static void SetCurrentMapLayout(u16 id) { ++layoutWrites; save.mapLayoutId = id; }
static u16 GetPlayerAvatarGraphicsIdByStateIdAndGender(int state, int gender) {
    assert(state == PLAYER_AVATAR_STATE_NORMAL && gender == 1);
    return 0x3f01;
}
static const struct HealLocation *GetHealLocation(u32 id) { assert(id == 1); return &center; }
"""
TEST = r"""
static void reset(int x, int y, int surf) {
    struct Coords16 old = {17+MAP_OFFSET,35+MAP_OFFSET};
    struct ObjectEvent player = {.active=1,.isPlayer=1,.graphicsId=surf ? OBJ_EVENT_GFX_JOE_SURFING : 0x3f01};
    struct ObjectEvent resident = {.active=1,.graphicsId=OBJ_EVENT_GFX_WOMAN_3,.movementType=MOVEMENT_TYPE_FACE_DOWN,
                                  .localId=1,.mapGroup=1,.mapNum=2,.initialCoords=old,.currentCoords=old};
    memset(&save,0,sizeof(save));
    memset(save.untouched,0xa9,sizeof(save.untouched));
    memset(gObjectEvents,0,sizeof(gObjectEvents));
    save.location=(struct WarpData){1,2,-1,-1,-1};
    save.pos=(struct Coords16){x,y};
    save.mapLayoutId=LAYOUT_JOHTO_ROUTE32;
    save.objectEvents[0]=gObjectEvents[0]=player;
    save.objectEvents[1]=gObjectEvents[1]=resident;
    for(int i=0;i<2;i++) {
        u16 gfx=gObjectEvents[i].graphicsId;
        save.objectEvents[i].graphicsId=(u16)((gfx>>8)|(gfx<<8));
        save.objectEvents[i].spriteId=127;
    }
    secondary.playerGender=1;
    layout=(struct MapLayout){32,167,newMap};
    events=(struct MapEvents){1,&residentTemplate};
    gMapHeader.events=&events;
    gMapHeader.mapLayoutId=LAYOUT_HGSS_JOHTO_ROUTE32;
    layoutWrites=0;
}
static void checkActor(const struct ObjectEvent *event, int x, int y, int elevation) {
    x+=MAP_OFFSET; y+=MAP_OFFSET;
    assert(event->currentCoords.x==x && event->currentCoords.y==y);
    assert(event->initialCoords.x==x && event->initialCoords.y==y);
    assert(event->previousCoords.x==x && event->previousCoords.y==y);
    assert(event->currentElevation==elevation && event->previousElevation==elevation);
}
static void checkCase(int x, int y, int surf, int expectedFlag) {
    reset(x,y,surf);
    int retained = x>=0 && x<32 && y>=0 && y<167 &&
        (sRoute32ContinueMask[y*32+x] & expectedFlag)==expectedFlag;
    Crossroads_MigrateRoute32Continue();
    int nx=save.pos.x, ny=save.pos.y;
    assert(nx>=0 && nx<32 && ny>=0 && ny<167);
    assert(((nx==x && ny==y)!=0)==retained || (surf && !retained && nx==x && ny==y));
    int cell=newMap[ny*32+nx], onWater=retained && surf;
    assert(!(cell & 0xc00) && (cell>>12)==(onWater ? 1:3));
    assert((sRoute32ContinueMask[ny*32+nx] & (onWater ? 2:5))==(onWater ? 2:5));
    for(int i=0;i<2;i++) {
        const struct ObjectEvent *slots=i ? save.objectEvents:gObjectEvents;
        checkActor(&slots[0],nx,ny,cell>>12);
        checkActor(&slots[1],residentTemplate.x,residentTemplate.y,residentTemplate.elevation);
    }
    u16 live=gObjectEvents[0].graphicsId;
    assert(live==(onWater ? OBJ_EVENT_GFX_JOE_SURFING : 0x3f01));
    assert(save.objectEvents[0].graphicsId==(u16)((live>>8)|(live<<8)));
    assert(save.objectEvents[0].spriteId==127);
    assert(save.mapLayoutId==LAYOUT_HGSS_JOHTO_ROUTE32 && layoutWrites==1);
    for(size_t i=0;i<sizeof(save.untouched);i++) assert(save.untouched[i]==0xa9);
    struct Save1 once=save;
    Crossroads_MigrateRoute32Continue();
    assert(!memcmp(&once,&save,sizeof(save)) && layoutWrites==1);
}
int main(void) {
    int count=0, wet=0;
    for(int y=0;y<64;y++) for(int x=0;x<28;x++) {
        int cell=oldMap[28*y+x];
        if(!(cell&0xc00)) {
            int surf=(cell>>12)==1;
            checkCase(x,y,surf,surf?2:5);
            count++;
            wet+=surf;
        }
    }
    int checkedSurf=0;
    for(int i=0;i<32*167;i++) if(sRoute32ContinueMask[i]==2) {
        checkCase(i%32,i/32,1,2);
        checkedSurf++;
        break;
    }
    assert(checkedSurf);
    checkCase(-32768,32767,1,2);
    checkCase(20,138,1,2);
    for(int i=0;i<4;i++) {
        reset(17,35,0);
        if (i==0) save.location.mapNum++;
        if (i==1) save.mapLayoutId=LAYOUT_HGSS_JOHTO_ROUTE32;
        if (i==2) gMapHeader.mapLayoutId=LAYOUT_JOHTO_ROUTE32;
        if (i==3) layout.height=63;
        struct Save1 before=save;
        Crossroads_MigrateRoute32Continue();
        assert(!memcmp(&before,&save,sizeof(save)) && !layoutWrites);
    }
    reset(17,35,0);
    gObjectEvents[1].localId=2;
    struct ObjectEvent other=save.objectEvents[1];
    Crossroads_MigrateRoute32Continue();
    assert(!memcmp(&other,&save.objectEvents[1],sizeof(other)));
    reset(17,35,0);
    save.location.mapNum++;
    save.escapeWarp=(struct WarpData){1,2,-1,18,56};
    Crossroads_MigrateRoute32Continue();
    assert(save.escapeWarp.x==14 && save.escapeWarp.y==150 && !layoutWrites);
    save.escapeWarp.warpId=1; save.escapeWarp.y=56; save.escapeWarp.x=18;
    Crossroads_MigrateRoute32Continue();
    assert(save.escapeWarp.y==56 && save.escapeWarp.x==18);
    SetLastHealLocationWarp(1);
    assert(save.lastHealLocation.x==20 && save.lastHealLocation.y==138 && save.lastHealLocation.warpId==-1);
    SetWarpDestinationToHealLocation(1);
    assert(sWarpDestination.y==138 && sWarpDestination.x==20);
    SetEscapeWarp(1,2,-1,14,150);
    SetWarpDestinationToEscapeWarp();
    assert(sWarpDestination.y==150 && sWarpDestination.x==14 && sWarpDestination.warpId==-1);
    SetDynamicWarpWithCoords(0,1,2,-1,20,138);
    assert(save.dynamicWarp.y==138);
    printf("PASS %d traversable legacy coordinates (%d water), resident, old escape, new-layout guard, signed warp coordinates. Host C fixtures.\n",count,wet);
    return 0;
}
"""

if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="route32-continue-") as tmp:
        fixture(Path(tmp))
