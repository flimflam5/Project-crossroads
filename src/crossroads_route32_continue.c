#include "global.h"
#include "crossroads_continue.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "overworld.h"
#include "constants/event_objects.h"
#include "constants/event_object_movement.h"
#include "constants/layouts.h"
#include "constants/maps.h"

enum
{
    ROUTE32_WIDTH = 32,
    ROUTE32_HEIGHT = 167,
    LANDING_DRY = 1,
    LANDING_SURF = 2,
    LANDING_PUBLIC = 4,
};

static const u8 sRoute32ContinueMask[] = INCBIN_U8("data/layouts/HgssJohtoRoute32/safe_continue.bin");
_Static_assert(sizeof(sRoute32ContinueMask) == ROUTE32_WIDTH * ROUTE32_HEIGHT, "Route 32 landing mask size");

static void PlaceObject(struct ObjectEvent *event, struct Coords16 tile, u8 elevation)
{
    tile.x += MAP_OFFSET;
    tile.y += MAP_OFFSET;
    event->currentCoords = tile;
    event->initialCoords = tile;
    event->previousCoords = tile;
    event->currentElevation = elevation;
    event->previousElevation = elevation;
}

static bool32 WasSurfing(const struct ObjectEvent *livePlayer)
{
    // LoadObjectEvents already decoded the original byte-swapped graphics ID.
    return livePlayer->graphicsId == OBJ_EVENT_GFX_JOE_SURFING
        || livePlayer->graphicsId == OBJ_EVENT_GFX_BRENDAN_SURFING
        || livePlayer->graphicsId == OBJ_EVENT_GFX_MAY_SURFING;
}

static bool32 HasLandingFlag(struct Coords16 tile, u8 flag)
{
    return tile.x >= 0 && tile.x < ROUTE32_WIDTH && tile.y >= 0 && tile.y < ROUTE32_HEIGHT
        && (sRoute32ContinueMask[tile.y * ROUTE32_WIDTH + tile.x] & flag) == flag;
}

static struct Coords16 FindDryLanding(struct Coords16 old)
{
    struct Coords16 best = old;
    int bestDistance = 0x7FFFFFFF;
    struct Coords16 tile;

    for (tile.y = 0; tile.y < ROUTE32_HEIGHT; tile.y++)
    {
        for (tile.x = 0; tile.x < ROUTE32_WIDTH; tile.x++)
        {
            if (HasLandingFlag(tile, LANDING_DRY | LANDING_PUBLIC))
            {
                int dx = tile.x - old.x;
                int dy = tile.y - old.y;
                int distance = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);
                if (distance < bestDistance)
                {
                    best = tile;
                    bestDistance = distance;
                }
            }
        }
    }
    return best;
}

static void MoveRoute32Resident(void)
{
    // Continue restores old active sprites before it reloads map templates.
    const struct ObjectEventTemplate *resident;
    u32 i;
    if (gMapHeader.events->objectEventCount == 0)
        return;
    resident = &gMapHeader.events->objectEvents[0];
    if (resident->localId != 1 || resident->graphicsId != OBJ_EVENT_GFX_WOMAN_3
     || resident->movementType != MOVEMENT_TYPE_FACE_DOWN)
        return;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *live = &gObjectEvents[i];
        struct ObjectEvent *saved = &gSaveBlock1Ptr->objectEvents[i];
        if (live->active && !live->isPlayer && live->mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE32)
         && live->mapNum == MAP_NUM(MAP_JOHTO_ROUTE32) && live->localId == resident->localId
         && live->graphicsId == resident->graphicsId && live->movementType == resident->movementType
         && live->initialCoords.x == 17 + MAP_OFFSET && live->initialCoords.y == 35 + MAP_OFFSET
         && live->currentCoords.x == live->initialCoords.x && live->currentCoords.y == live->initialCoords.y
         && saved->active && !saved->isPlayer && saved->mapGroup == live->mapGroup
         && saved->mapNum == live->mapNum && saved->localId == live->localId)
        {
            struct Coords16 position = {resident->x, resident->y};
            PlaceObject(live, position, resident->elevation);
            PlaceObject(saved, position, resident->elevation);
        }
    }
}

void Crossroads_MigrateRoute32Continue(void)
{
    const struct MapLayout *route;
    struct WarpData *escape = &gSaveBlock1Ptr->escapeWarp;
    struct Coords16 tile;
    bool32 surf = FALSE;
    u32 player;
    u8 elevation;

    // An old Union Cave battery can still carry the old mouth's escape warp.
    // No current exterior threshold leads to this former landing.
    if (escape->mapGroup == MAP_GROUP(MAP_JOHTO_ROUTE32) && escape->mapNum == MAP_NUM(MAP_JOHTO_ROUTE32)
     && escape->warpId == WARP_ID_NONE && escape->x == 18 && escape->y == 56)
    {
        escape->x = 14;
        escape->y = 150;
    }

    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(MAP_JOHTO_ROUTE32)
     || gSaveBlock1Ptr->location.mapNum != MAP_NUM(MAP_JOHTO_ROUTE32)
     || gSaveBlock1Ptr->mapLayoutId != LAYOUT_JOHTO_ROUTE32
     || gMapHeader.mapLayoutId != LAYOUT_HGSS_JOHTO_ROUTE32)
        return;

    route = GetMapLayout(gMapHeader.mapLayoutId);
    if (route->width != ROUTE32_WIDTH || route->height != ROUTE32_HEIGHT)
        return;

    tile = gSaveBlock1Ptr->pos;
    for (player = 0; player < OBJECT_EVENTS_COUNT; player++)
        if (gObjectEvents[player].active && gObjectEvents[player].isPlayer)
            break;

    if (player < OBJECT_EVENTS_COUNT)
        surf = WasSurfing(&gObjectEvents[player]);
    if (!HasLandingFlag(tile, surf ? LANDING_SURF : (LANDING_DRY | LANDING_PUBLIC)))
    {
        tile = FindDryLanding(tile);
        if (!HasLandingFlag(tile, LANDING_DRY | LANDING_PUBLIC))
            return;
    }

    MoveRoute32Resident();

    elevation = route->map[tile.y * ROUTE32_WIDTH + tile.x] >> 12;
    gSaveBlock1Ptr->pos = tile;
    if (player < OBJECT_EVENTS_COUNT)
    {
        struct ObjectEvent *live = &gObjectEvents[player];
        struct ObjectEvent *saved = &gSaveBlock1Ptr->objectEvents[player];
        PlaceObject(live, tile, elevation);
        PlaceObject(saved, tile, elevation);
        if (surf && !HasLandingFlag(tile, LANDING_SURF))
        {
            u16 walking = GetPlayerAvatarGraphicsIdByStateIdAndGender(PLAYER_AVATAR_STATE_NORMAL, gSaveBlock2Ptr->playerGender);
            live->graphicsId = walking;
            saved->graphicsId = (walking >> 8) | (walking << 8);
            saved->spriteId = 127;
        }
    }
    SetCurrentMapLayout(gMapHeader.mapLayoutId);
}
