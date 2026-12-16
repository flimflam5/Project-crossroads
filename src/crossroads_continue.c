#include "global.h"
#include "johto_exploration.h"
#include "crossroads_continue.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "metatile_behavior.h"
#include "constants/maps.h"
#include "constants/layouts.h"
#include "constants/event_objects.h"
#include "constants/event_object_movement.h"
#include "constants/heal_locations.h"
#include "constants/azalea_kiln_door.h"
#include "overworld.h"

// Authored masks are generated with the corresponding reconstructed floors.
// Bit 0 marks walkable saves; bit 1 marks Surf saves; bit 2 marks dry fallback
// tiles in the public component. Valid new saves in other components stay put,
// but a blocked legacy position must not be moved into an isolated side area.
// Matching map IDs and exact dimensions prevent use on earlier 28x22 floors.
#define UNION_CONTINUE_DRY      1
#define UNION_CONTINUE_SURF     2
#define UNION_CONTINUE_FALLBACK 4
static const u8 sRuinsExpandedHallContinueMask[] = INCBIN_U8("data/layouts/RuinsOfAlph_UndergroundHall/safe_continue_expanded.bin");
_Static_assert(sizeof(sRuinsExpandedHallContinueMask) == 32 * 64, "Ruins expanded hall continue mask size");

static const u8 sUnionCave1FContinueMask[] = INCBIN_U8("data/layouts/UnionCave_1F/safe_continue.bin");
static const u8 sUnionCaveB1FContinueMask[] = INCBIN_U8("data/layouts/UnionCave_2F/safe_continue.bin");
static const u8 sUnionCaveB2FContinueMask[] = INCBIN_U8("data/layouts/UnionCave_3F/safe_continue.bin");
_Static_assert(sizeof(sUnionCave1FContinueMask) == 32 * 96, "Union Cave 1F continue mask size");
_Static_assert(sizeof(sUnionCaveB1FContinueMask) == 32 * 64, "Union Cave B1F continue mask size");
_Static_assert(sizeof(sUnionCaveB2FContinueMask) == 32 * 96, "Union Cave B2F continue mask size");

static const u8 *GetUnionCaveContinueMask(void)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_UNION_CAVE_1_F))
        return NULL;
    if (gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_UNION_CAVE_1_F)
     && layout->width == 32 && layout->height == 96)
        return sUnionCave1FContinueMask;
    if (gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_UNION_CAVE_2_F)
     && layout->width == 32 && layout->height == 64)
        return sUnionCaveB1FContinueMask;
    if (gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_UNION_CAVE_3_F)
     && layout->width == 32 && layout->height == 96)
        return sUnionCaveB2FContinueMask;
    return NULL;
}

// This mask applies only to the new HGSS hall. A legacy coordinate is safe
// only when it belongs to the public, unobscured dry component. Do not impose
// that historical restriction on deliberate saves made on the new layout.
static const u8 *GetRuinsExpandedHallContinueMask(void)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL)
     && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL)
     && gMapHeader.mapLayoutId == LAYOUT_HGSS_RUINS_HALL_EXPANDED
     && layout->width == 32 && layout->height == 64)
        return sRuinsExpandedHallContinueMask;
    return NULL;
}

static const u8 sCherrygroveContinue[] = INCBIN_U8("data/layouts/HgssCherrygrove/safe_continue.bin");
static const u8 sCherrygroveCenterContinue[] = INCBIN_U8("data/layouts/HgssCherrygrove/center_continue.bin");
static const u8 sCherrygroveMartContinue[] = INCBIN_U8("data/layouts/HgssCherrygrove/mart_continue.bin");

_Static_assert(sizeof(sCherrygroveContinue) == 64 * 32, "Cherrygrove safe mask");
_Static_assert(sizeof(sCherrygroveCenterContinue) == 17 * 21, "Cherrygrove Center safe mask");
_Static_assert(sizeof(sCherrygroveMartContinue) == 14 * 13, "Cherrygrove Mart safe mask");

static const u8 *GetCherrygroveContinueMask(void)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_CHERRYGROVE_CITY))
        return NULL;
    switch (gSaveBlock1Ptr->location.mapNum)
    {
    case MAP_NUM(MAP_CHERRYGROVE_CITY):
        if (gMapHeader.mapLayoutId == LAYOUT_HGSS_CHERRYGROVE && layout->width == 64 && layout->height == 32)
            return sCherrygroveContinue;
        break;
    case MAP_NUM(MAP_CHERRYGROVE_CITY_POKEMON_CENTER_1_F):
        if (gMapHeader.mapLayoutId == LAYOUT_HGSS_ECRUTEAKCITY_POKEMONCENTER_1F
         && layout->width == 17 && layout->height == 21)
            return sCherrygroveCenterContinue;
        break;
    case MAP_NUM(MAP_CHERRYGROVE_CITY_MART):
        if (gMapHeader.mapLayoutId == LAYOUT_HGSS_ECRUTEAKCITY_MART
         && layout->width == 14 && layout->height == 13)
            return sCherrygroveMartContinue;
        break;
    }
    return NULL;
}

static bool32 IsLegacyCherrygrove(const u8 *mask)
{
    return (mask == sCherrygroveContinue && gSaveBlock1Ptr->mapLayoutId == LAYOUT_CHERRYGROVE_CITY)
        || (mask == sCherrygroveCenterContinue && gSaveBlock1Ptr->mapLayoutId == LAYOUT_OLIVINE_POKEMON_CENTER_1F)
        || (mask == sCherrygroveMartContinue && gSaveBlock1Ptr->mapLayoutId == LAYOUT_MART);
}

static const u8 sAlphWorldContinue[] = INCBIN_U8("data/layouts/HgssRuinsAlphWorld/continue.bin");
_Static_assert(sizeof(sAlphWorldContinue) == 40 * 64, "Alph public continue mask size");

static bool32 IsAlphWorld(void)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_RUINS_OF_ALPH)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_RUINS_OF_ALPH)
        && gMapHeader.mapLayoutId == LAYOUT_HGSS_RUINS_ALPH_WORLD
        && gMapHeader.mapLayout->width == 40 && gMapHeader.mapLayout->height == 64;
}

static const u8 sRoute30Continue[] = INCBIN_U8("data/layouts/HgssRoute30/safe_continue.bin");
_Static_assert(sizeof(sRoute30Continue) == 32 * 96, "Route 30 continue mask size");

static bool32 IsHgssRoute30(void)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE30)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE30)
        && gMapHeader.mapLayoutId == LAYOUT_HGSS_ROUTE30
        && gMapHeader.mapLayout->width == 32 && gMapHeader.mapLayout->height == 96;
}

// The newly built kiln replaced formerly walkable grass. Its roof can draw
// over a player even on an otherwise passable cell, so old saves in its small
// footprint must land on visible open ground when continuing.
static bool32 IsAzaleaKilnFootprint(s16 x, s16 y)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_AZALEA_TOWN)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_AZALEA_TOWN)
        && x >= AZALEA_KILN_ORIGIN_X && x < AZALEA_KILN_ORIGIN_X + AZALEA_KILN_WIDTH
        && y >= AZALEA_KILN_ORIGIN_Y && y < AZALEA_KILN_ORIGIN_Y + AZALEA_KILN_HEIGHT;
}

// The public Ruins hall facade replaces twelve previously walkable cells.
// Restrict this test to the reconstructed layout so the older map is intact.
static bool32 IsRuinsHallFootprint(s16 x, s16 y)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_RUINS_OF_ALPH)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_RUINS_OF_ALPH)
        && gMapHeader.mapLayoutId == LAYOUT_HGSS_RUINS_OF_ALPH
        && x >= 13 && x < 16 && y >= 12 && y < 16;
}

static bool32 IsClearContinueTile(s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    const u8 *unionMask = GetUnionCaveContinueMask();
    const u8 *hallMask = GetRuinsExpandedHallContinueMask();
    u16 block;
    u32 i;
    if (x < 0 || y < 0 || x >= layout->width || y >= layout->height || IsAzaleaKilnFootprint(x, y) || IsRuinsHallFootprint(x, y))
        return FALSE;
    block = layout->map[y * layout->width + x];
    if ((block & MAPGRID_COLLISION_MASK) || (block >> 12) != 3)
        return FALSE;
    const u8 *cherrygroveMask = GetCherrygroveContinueMask();
    if (cherrygroveMask != NULL && !(cherrygroveMask[y * layout->width + x] & UNION_CONTINUE_FALLBACK))
        return FALSE;
    if (IsAlphWorld() && !(sAlphWorldContinue[y * layout->width + x] & UNION_CONTINUE_FALLBACK))
        return FALSE;
    if (IsHgssRoute30() && !(sRoute30Continue[y * layout->width + x] & UNION_CONTINUE_FALLBACK))
        return FALSE;
    if ((unionMask != NULL && !(unionMask[y * layout->width + x] & UNION_CONTINUE_FALLBACK))
     || (hallMask != NULL && !(hallMask[y * layout->width + x] & UNION_CONTINUE_FALLBACK)))
        return FALSE;
    for (i = 0; i < gMapHeader.events->warpCount; i++)
        if (gMapHeader.events->warps[i].x == x && gMapHeader.events->warps[i].y == y)
            return FALSE;
    for (i = 0; i < gMapHeader.events->objectEventCount; i++)
        if (gMapHeader.events->objectEvents[i].x == x && gMapHeader.events->objectEvents[i].y == y)
            return FALSE;
    return TRUE;
}

// Fresh Alpha-based games have an all-zero heal warp until a Center is visited.
// Do not replace any real Center choice, including legitimate future Hoenn visits.
void Crossroads_EnsureAreaRespawn(void)
{
    const struct WarpData *heal = &gSaveBlock1Ptr->lastHealLocation;
    if (Johto_IsExplorationGroup(gSaveBlock1Ptr->location.mapGroup)
     && heal->mapGroup == 0 && heal->mapNum == 0 && heal->warpId == 0
     && heal->x == 0 && heal->y == 0)
        SetLastHealLocationWarp(HEAL_LOCATION_OLIVINE_CITY);
    // Preserve the chosen Center for pre-HGSS saves whose outdoor doorway moved.
    if (heal->mapGroup == MAP_GROUP(MAP_ECRUTEAK_CITY)
     && heal->mapNum == MAP_NUM(MAP_ECRUTEAK_CITY)
     && heal->warpId == WARP_ID_NONE && heal->x == 21 && heal->y == 35)
        SetLastHealLocationWarp(HEAL_LOCATION_ECRUTEAK_CITY);
    if (heal->mapGroup == MAP_GROUP(MAP_VIOLET_CITY)
     && heal->mapNum == MAP_NUM(MAP_VIOLET_CITY)
     && heal->warpId == WARP_ID_NONE && heal->x == 35 && heal->y == 33)
        SetLastHealLocationWarp(HEAL_LOCATION_VIOLET_CITY);
    if (heal->mapGroup == MAP_GROUP(MAP_OLIVINE_CITY)
     && heal->mapNum == MAP_NUM(MAP_OLIVINE_CITY)
     && heal->warpId == WARP_ID_NONE && heal->x == 11 && heal->y == 22)
        SetLastHealLocationWarp(HEAL_LOCATION_OLIVINE_CITY);
}

static bool32 SavedPlayerWasSurfing(void)
{
    u32 i;

    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        const struct ObjectEvent *event = &gSaveBlock1Ptr->objectEvents[i];
        u16 graphicsId = (event->graphicsId >> 8) | (event->graphicsId << 8);

        if (event->spriteId != 127)
            graphicsId &= 0xFF;
        if (event->isPlayer
         && (graphicsId == OBJ_EVENT_GFX_JOE_SURFING
          || graphicsId == OBJ_EVENT_GFX_BRENDAN_SURFING
          || graphicsId == OBJ_EVENT_GFX_MAY_SURFING))
            return TRUE;
    }
    return FALSE;
}

// Former public layouts used compact walkable coordinates unrelated to the
// two HGSS cells. Keep positions only where the corresponding player state
// can leave safely. New saves may deliberately be on either side of a pool.
static bool32 IsAlphWorldPositionSafe(s16 x, s16 y, bool32 legacy)
{
    u8 flags, needed;
    if (!IsAlphWorld())
        return TRUE;
    flags = sAlphWorldContinue[y * gMapHeader.mapLayout->width + x];
    if (SavedPlayerWasSurfing())
        needed = UNION_CONTINUE_SURF;
    else
        needed = legacy ? UNION_CONTINUE_FALLBACK : UNION_CONTINUE_DRY;
    return (flags & needed) != 0;
}

static bool32 NeedsLegacyRuinsExpandedHallRelocation(bool32 legacy, s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    const u8 *mask = GetRuinsExpandedHallContinueMask();
    if (!legacy || mask == NULL)
        return FALSE;
    if (x < 0 || y < 0 || x >= layout->width || y >= layout->height)
        return TRUE;
    return SavedPlayerWasSurfing() || !(mask[y * layout->width + x] & UNION_CONTINUE_FALLBACK);
}

// The 24-row Route 33 used one stationary woman at (19,15). Continue restores
// active object events separately from the newly loaded map templates; leaving
// this old instance in place blocks the reconstructed cave approach. Migrate
// only the exact former resident, and update both the live and saved copies.
// The current template is checked as well, so another map edit cannot silently
// turn this into a relocation of a different NPC.
static void MigrateStationaryActor(u8 localId, s16 oldX, s16 oldY, s16 newX, s16 newY, u16 graphicsId, u8 movementType)
{
    const struct ObjectEventTemplate *resident;
    u32 i;
    if (gMapHeader.events->objectEventCount < localId)
        return;

    resident = &gMapHeader.events->objectEvents[localId - 1];
    if (resident->localId != localId || resident->graphicsId != graphicsId
     || resident->movementType != movementType
     || resident->x != newX || resident->y != newY)
        return;

    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *saved = &gSaveBlock1Ptr->objectEvents[i];
        struct ObjectEvent *live = &gObjectEvents[i];
        u16 savedGraphics = (saved->graphicsId >> 8) | (saved->graphicsId << 8);
        if (saved->spriteId != 127)
            savedGraphics &= 0xFF;
        if (!saved->active || saved->isPlayer || saved->localId != localId
         || saved->mapGroup != gSaveBlock1Ptr->location.mapGroup
         || saved->mapNum != gSaveBlock1Ptr->location.mapNum
         || savedGraphics != graphicsId
         || saved->movementType != movementType
         || saved->initialCoords.x != oldX + MAP_OFFSET || saved->initialCoords.y != oldY + MAP_OFFSET
         || saved->currentCoords.x != oldX + MAP_OFFSET || saved->currentCoords.y != oldY + MAP_OFFSET
         || !live->active || live->isPlayer || live->localId != localId
         || live->mapGroup != gSaveBlock1Ptr->location.mapGroup
         || live->mapNum != gSaveBlock1Ptr->location.mapNum
         || live->graphicsId != graphicsId
         || live->movementType != movementType
         || live->initialCoords.x != oldX + MAP_OFFSET || live->initialCoords.y != oldY + MAP_OFFSET
         || live->currentCoords.x != oldX + MAP_OFFSET || live->currentCoords.y != oldY + MAP_OFFSET)
            continue;

        saved->initialCoords.x = saved->currentCoords.x = saved->previousCoords.x = resident->x + MAP_OFFSET;
        saved->initialCoords.y = saved->currentCoords.y = saved->previousCoords.y = resident->y + MAP_OFFSET;
        live->initialCoords.x = live->currentCoords.x = live->previousCoords.x = resident->x + MAP_OFFSET;
        live->initialCoords.y = live->currentCoords.y = live->previousCoords.y = resident->y + MAP_OFFSET;
    }
}

static void MigrateStationaryRouteResident(void)
{
    if (IsAlphWorld() && gSaveBlock1Ptr->mapLayoutId != LAYOUT_HGSS_RUINS_ALPH_WORLD)
        MigrateStationaryActor(1, 23, 21, 19, 28, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
    else if (IsHgssRoute30() && gSaveBlock1Ptr->mapLayoutId == LAYOUT_JOHTO_ROUTE30)
        MigrateStationaryActor(1, 17, 25, 4, 18, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
    else if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE36)
          && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE36)
          && gSaveBlock1Ptr->mapLayoutId == LAYOUT_JOHTO_ROUTE36
          && gMapHeader.mapLayoutId == LAYOUT_HGSS_ROUTE36)
        MigrateStationaryActor(1, 31, 17, 83, 21, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
    else if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE29)
          && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE29)
          && gSaveBlock1Ptr->mapLayoutId == LAYOUT_JOHTO_ROUTE29
          && gMapHeader.mapLayoutId == LAYOUT_HGSS_JOHTO_ROUTE29)
        MigrateStationaryActor(1, 29, 17, 32, 20, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
    else if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE33)
          && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE33)
          && gMapHeader.mapLayout->width == 32 && gMapHeader.mapLayout->height == 32)
        MigrateStationaryActor(1, 19, 15, 21, 25, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
}

static void MigrateCherrygroveActors(const u8 *mask)
{
    if (mask == sCherrygroveContinue)
    {
        MigrateStationaryActor(1, 27, 25, 49, 23, OBJ_EVENT_GFX_WOMAN_3, MOVEMENT_TYPE_FACE_DOWN);
        MigrateStationaryActor(2, 19, 18, 42, 15, OBJ_EVENT_GFX_MAN_1, MOVEMENT_TYPE_FACE_DOWN);
        MigrateStationaryActor(3, 29, 17, 50, 18, OBJ_EVENT_GFX_WOMAN_5, MOVEMENT_TYPE_FACE_DOWN);
        MigrateStationaryActor(4, 17, 28, 54, 12, OBJ_EVENT_GFX_EXPERT_M, MOVEMENT_TYPE_FACE_DOWN);
    }
    else if (mask == sCherrygroveCenterContinue)
    {
        MigrateStationaryActor(1, 7, 2, 8, 11, OBJ_EVENT_GFX_NURSE, MOVEMENT_TYPE_FACE_DOWN);
        MigrateStationaryActor(2, 2, 3, 4, 18, OBJ_EVENT_GFX_SAILOR, MOVEMENT_TYPE_FACE_DOWN);
    }
    else if (mask == sCherrygroveMartContinue)
    {
        MigrateStationaryActor(1, 1, 3, 2, 6, OBJ_EVENT_GFX_MART_EMPLOYEE, MOVEMENT_TYPE_FACE_RIGHT);
        MigrateStationaryActor(2, 5, 5, 7, 4, OBJ_EVENT_GFX_MAN_3, MOVEMENT_TYPE_FACE_DOWN);
    }
}

static u16 OriginalMapId(void)
{
    return (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
}

static bool32 IsOriginalJohtoMap(void)
{
    switch (OriginalMapId())
    {
#include "data/johto_original_map_cases.inc"
    default:
        return FALSE;
    }
}

static void MigrateOriginalJohtoActors(void)
{
    switch (OriginalMapId())
    {
#include "data/johto_original_actor_moves.inc"
    default:
        break;
    }
}

static const u8 sOriginalLakeContinue[] = INCBIN_U8("data/layouts/BlackLedgerLakeOfRage/continue.bin");
_Static_assert(sizeof(sOriginalLakeContinue) == 48 * 44, "Lake Continue mask");

static bool32 IsLegacyLakeIslandLanding(s16 x, s16 y)
{
    if (gMapHeader.mapLayoutId != LAYOUT_BL_LAKE_OF_RAGE
     || gSaveBlock1Ptr->mapLayoutId == LAYOUT_BL_LAKE_OF_RAGE)
        return FALSE;
    if (x < 0 || x >= 48 || y < 0 || y >= 44)
        return TRUE;
    if (SavedPlayerWasSurfing() && (sOriginalLakeContinue[y * 48 + x] & UNION_CONTINUE_SURF))
        return FALSE;
    return !(sOriginalLakeContinue[y * 48 + x] & UNION_CONTINUE_FALLBACK);
}

// A clear collision bit does not guarantee that a saved avatar can move on
// a rebuilt map. Check its elevation, field mode and any active warp as well.
static bool32 NeedsRebuiltMapRelocation(s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    u16 block, elevation;
    u32 i;

    bool32 route33 = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE33)
                  && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE33)
                  && layout->width == 32 && layout->height == 32;
    bool32 route31 = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE31)
                  && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE31)
                  && layout->width == 64 && layout->height == 32;
    bool32 route29 = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE29)
                  && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE29)
                  && gMapHeader.mapLayoutId == LAYOUT_HGSS_JOHTO_ROUTE29;
    bool32 gateApproach = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE46)
                       && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE46)
                       && gMapHeader.mapLayoutId == LAYOUT_HGSS_ROUTE46_GATE_APPROACH;
    bool32 original = IsOriginalJohtoMap();
    if ((!route33 && !route31 && !route29 && !gateApproach && !original && !Crossroads_IsNewBarkLayout(gMapHeader.mapLayoutId))
     || x < 0 || y < 0 || x >= layout->width || y >= layout->height)
        return FALSE;

    for (i = 0; i < gMapHeader.events->warpCount; i++)
        if (gMapHeader.events->warps[i].x == x && gMapHeader.events->warps[i].y == y)
            return TRUE;

    block = layout->map[y * layout->width + x];
    elevation = block >> 12;
    if (elevation == 3)
    {
        // A formerly surfable cell may now be dry land on the service road.
        // Reuse normal dry fallback to restore Joe's walking graphics.
        if ((original || Crossroads_IsNewBarkLayout(gMapHeader.mapLayoutId)) && SavedPlayerWasSurfing())
            return TRUE;
        return FALSE;
    }
    if (elevation == 1 && SavedPlayerWasSurfing())
    {
        u32 behavior = GetAttributeByMetatileIdAndMapLayout(
            block & MAPGRID_METATILE_ID_MASK, METATILE_ATTRIBUTE_BEHAVIOR, layout->isFrlg);
        if (MetatileBehavior_IsSurfableWaterOrUnderwater(behavior))
            return FALSE;
    }
    return TRUE;
}

static bool32 NeedsDryLanding(s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    bool32 reconstructedWater =
        (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_VIOLET_CITY)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_VIOLET_CITY))
     || (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_OLIVINE_CITY)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_OLIVINE_CITY));
    if (!reconstructedWater
     || x < 0 || y < 0 || x >= layout->width || y >= layout->height
     || (layout->map[y * layout->width + x] >> 12) != 1)
        return FALSE;
    // An old walking save can now occupy the reference pond or waterfront.
    // Preserve actual Surf saves; only move a walking avatar to nearby dry
    // ground on Continue.
    return !SavedPlayerWasSurfing();
}

static bool32 NeedsUnionCaveRelocation(s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    const u8 *mask = GetUnionCaveContinueMask();
    u8 needed;
    if (mask == NULL)
        return FALSE;
    if (x < 0 || y < 0 || x >= layout->width || y >= layout->height)
        return TRUE;
    needed = SavedPlayerWasSurfing() ? UNION_CONTINUE_SURF : UNION_CONTINUE_DRY;
    return !(mask[y * layout->width + x] & needed);
}

// New cave geometry has appended layout identities. The saved layout ID is
// still the legacy ID on the first Continue, before SetCurrentMapLayout updates
// it. This distinguishes an old coordinate which happens to be walkable in an
// isolated pocket from a deliberate new save there without adding save fields.
static bool32 IsLegacyUnionCaveLayout(u16 savedLayout)
{
    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_UNION_CAVE_1_F))
        return FALSE;
    switch (gSaveBlock1Ptr->location.mapNum)
    {
    case MAP_NUM(MAP_UNION_CAVE_1_F):
        return savedLayout == LAYOUT_UNION_CAVE_1_F && gMapHeader.mapLayoutId == LAYOUT_HGSS_UNION_CAVE_1_F;
    case MAP_NUM(MAP_UNION_CAVE_2_F):
        return savedLayout == LAYOUT_UNION_CAVE_2_F && gMapHeader.mapLayoutId == LAYOUT_HGSS_UNION_CAVE_2_F;
    case MAP_NUM(MAP_UNION_CAVE_3_F):
        return savedLayout == LAYOUT_UNION_CAVE_3_F && gMapHeader.mapLayoutId == LAYOUT_HGSS_UNION_CAVE_3_F;
    default:
        return FALSE;
    }
}

static bool32 NeedsLegacyUnionCaveRelocation(bool32 legacy, s16 x, s16 y)
{
    const struct MapLayout *layout = gMapHeader.mapLayout;
    const u8 *mask = GetUnionCaveContinueMask();
    if (!legacy || mask == NULL)
        return FALSE;
    if (x < 0 || y < 0 || x >= layout->width || y >= layout->height)
        return TRUE;
    return !(mask[y * layout->width + x] & UNION_CONTINUE_FALLBACK);
}

bool32 Crossroads_PrepareContinue(void)
{
    const struct MapLayout *layout;
    s16 x, y, nx, ny, radius;
    u32 i;
    const u8 *cherrygroveMask;
    bool32 legacyCherrygrove, legacyRoute30, legacyRoute36, legacyUnionCave, legacyRuins, legacyRuinsExpandedHall;
    if (!Johto_IsExplorationGroup(gSaveBlock1Ptr->location.mapGroup))
        return FALSE;
    Crossroads_EnsureAreaRespawn();
    MigrateStationaryRouteResident();
    MigrateOriginalJohtoActors();
    cherrygroveMask = GetCherrygroveContinueMask();
    legacyCherrygrove = IsLegacyCherrygrove(cherrygroveMask);
    if (legacyCherrygrove)
        MigrateCherrygroveActors(cherrygroveMask);
    bool32 legacyAlphWorld = IsAlphWorld() && gSaveBlock1Ptr->mapLayoutId != LAYOUT_HGSS_RUINS_ALPH_WORLD;
    legacyRoute30 = IsHgssRoute30() && gSaveBlock1Ptr->mapLayoutId == LAYOUT_JOHTO_ROUTE30;
    legacyRoute36 = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE36)
                 && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_ROUTE36)
                 && gSaveBlock1Ptr->mapLayoutId == LAYOUT_JOHTO_ROUTE36
                 && gMapHeader.mapLayoutId == LAYOUT_HGSS_ROUTE36;
    legacyUnionCave = IsLegacyUnionCaveLayout(gSaveBlock1Ptr->mapLayoutId);
    legacyRuins = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_RUINS_OF_ALPH)
               && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_RUINS_OF_ALPH)
               && gSaveBlock1Ptr->mapLayoutId == LAYOUT_RUINS_OF_ALPH
               && gMapHeader.mapLayoutId == LAYOUT_HGSS_RUINS_OF_ALPH;
    legacyRuinsExpandedHall = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL)
                           && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_RUINS_OF_ALPH_UNDERGROUND_HALL)
                           && gSaveBlock1Ptr->mapLayoutId == LAYOUT_RUINS_OF_ALPH_UNDERGROUND_HALL
                           && gMapHeader.mapLayoutId == LAYOUT_HGSS_RUINS_HALL_EXPANDED;
    // The old B2F was a single room. In the reconstructed map its dry
    // components require Surf or a Ruins puzzle to reach the public exit;
    // a legacy save cannot be assumed to have either. Migrate it once to the
    // public B1F component instead of potentially trapping the player.
    if (legacyUnionCave
     && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_UNION_CAVE_3_F))
    {
        gSaveBlock1Ptr->location.mapGroup = MAP_GROUP(MAP_UNION_CAVE_2_F);
        gSaveBlock1Ptr->location.mapNum = MAP_NUM(MAP_UNION_CAVE_2_F);
        gSaveBlock1Ptr->location.warpId = WARP_ID_NONE;
        gSaveBlock1Ptr->location.x = WARP_ID_NONE;
        gSaveBlock1Ptr->location.y = WARP_ID_NONE;
        gMapHeader = *Overworld_GetMapHeaderByGroupAndId(MAP_GROUP(MAP_UNION_CAVE_2_F), MAP_NUM(MAP_UNION_CAVE_2_F));
    }
    bool32 oldLakeIsland = IsLegacyLakeIslandLanding(gSaveBlock1Ptr->pos.x, gSaveBlock1Ptr->pos.y);
    // Old saves inside a shared-layout room must use that room's new dedicated
    // layout. Map/layout identities remain appended/stable; save format is intact.
    if (gSaveBlock1Ptr->mapLayoutId != gMapHeader.mapLayoutId)
        SetCurrentMapLayout(gMapHeader.mapLayoutId);
    layout = gMapHeader.mapLayout;
    // These authored maps do not use persistent terrain puzzles. Old cached tiles
    // must not overlay new buildings, stairways or approved encounter grass.
    CpuFill16(0, gSaveBlock1Ptr->mapView, sizeof(gSaveBlock1Ptr->mapView));
    x = gSaveBlock1Ptr->pos.x;
    y = gSaveBlock1Ptr->pos.y;
    if (x >= 0 && y >= 0 && x < layout->width && y < layout->height
     && !(layout->map[y * layout->width + x] & MAPGRID_COLLISION_MASK)
     && !IsAzaleaKilnFootprint(x, y)
     && !(legacyRuins && IsRuinsHallFootprint(x, y))
     && (!legacyCherrygrove || (cherrygroveMask[y * layout->width + x]
          & (SavedPlayerWasSurfing() ? UNION_CONTINUE_SURF : UNION_CONTINUE_FALLBACK)))
     && (!legacyRoute30 || (sRoute30Continue[y * layout->width + x] & UNION_CONTINUE_FALLBACK))
     && (!legacyRoute36 || IsClearContinueTile(x, y))
     && IsAlphWorldPositionSafe(x, y, legacyAlphWorld)
     && !oldLakeIsland
     && !NeedsRebuiltMapRelocation(x, y)
     && !NeedsDryLanding(x, y)
     && !NeedsLegacyRuinsExpandedHallRelocation(legacyRuinsExpandedHall, x, y)
     && !NeedsLegacyUnionCaveRelocation(legacyUnionCave, x, y)
     && !NeedsUnionCaveRelocation(x, y))
    {
        bool32 occupied = FALSE;
        for (i = 0; i < gMapHeader.events->objectEventCount; i++)
            if (gMapHeader.events->objectEvents[i].x == x && gMapHeader.events->objectEvents[i].y == y)
                occupied = TRUE;
        if (!occupied)
            return TRUE;
    }
    // Repair blocked positions and legacy cave saves outside the public
    // component. Valid saves on the new layout keep their exact position.
    for (radius = 1; radius <= layout->width + layout->height; radius++)
        for (ny = y - radius; ny <= y + radius; ny++)
            for (nx = x - radius; nx <= x + radius; nx++)
            {
                s16 dx = nx > x ? nx - x : x - nx;
                s16 dy = ny > y ? ny - y : y - ny;
                if (dx + dy != radius || !IsClearContinueTile(nx, ny)
                 || (oldLakeIsland && !(sOriginalLakeContinue[ny * 48 + nx] & UNION_CONTINUE_FALLBACK)))
                    continue;
                // A relocated Surf save now lands on verified dry floor.
                // Continue restores avatar state from the saved/loaded player
                // graphics, not only its coordinates. Normalize both copies
                // here; valid water saves return above and remain untouched.
                // Mirror SaveObjectEvents' byte order and sentinel exactly.
                bool32 landFromSurf = SavedPlayerWasSurfing();
                u16 walkingGraphics = GetPlayerAvatarGraphicsIdByStateIdAndGender(
                    PLAYER_AVATAR_STATE_NORMAL, gSaveBlock2Ptr->playerGender);
                gSaveBlock1Ptr->pos.x = nx;
                gSaveBlock1Ptr->pos.y = ny;
                for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
                {
                    if (gObjectEvents[i].isPlayer)
                    {
                        gObjectEvents[i].initialCoords.x = gObjectEvents[i].currentCoords.x = gObjectEvents[i].previousCoords.x = nx + MAP_OFFSET;
                        gObjectEvents[i].initialCoords.y = gObjectEvents[i].currentCoords.y = gObjectEvents[i].previousCoords.y = ny + MAP_OFFSET;
                        if (landFromSurf)
                            gObjectEvents[i].graphicsId = walkingGraphics;
                    }
                    if (gSaveBlock1Ptr->objectEvents[i].isPlayer)
                    {
                        gSaveBlock1Ptr->objectEvents[i].initialCoords.x = gSaveBlock1Ptr->objectEvents[i].currentCoords.x = gSaveBlock1Ptr->objectEvents[i].previousCoords.x = nx + MAP_OFFSET;
                        gSaveBlock1Ptr->objectEvents[i].initialCoords.y = gSaveBlock1Ptr->objectEvents[i].currentCoords.y = gSaveBlock1Ptr->objectEvents[i].previousCoords.y = ny + MAP_OFFSET;
                        if (landFromSurf)
                        {
                            gSaveBlock1Ptr->objectEvents[i].graphicsId = (walkingGraphics >> 8) | (walkingGraphics << 8);
                            gSaveBlock1Ptr->objectEvents[i].spriteId = 127;
                        }
                    }
                }
                return TRUE;
            }
    return TRUE;
}
