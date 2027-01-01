#include "global.h"
#include "crossroads_alph.h"
#include "event_data.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "item_menu.h"
#include "overworld.h"
#include "pokemon.h"
#include "constants/battle.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/maps.h"
#include "constants/species.h"

#if IS_FRLG
bool32 Crossroads_AlphShouldUseWaterStone(void) { return FALSE; }
bool32 Crossroads_AlphShouldUseEscapeRope(void) { return FALSE; }
bool32 Crossroads_AlphShouldUseFlash(void) { return FALSE; }
void Crossroads_AlphSetChamberReturn(void) {}
#else
static bool32 AlphFacingNorthWall(u16 map)
{
    s16 x, y;

    if (gSaveBlock1Ptr->location.mapGroup != MAP_GROUP(map)
     || gSaveBlock1Ptr->location.mapNum != MAP_NUM(map))
        return FALSE;
    PlayerGetDestCoords(&x, &y);
    return x == 5 + MAP_OFFSET && y == 2 + MAP_OFFSET
        && GetPlayerFacingDirection() == DIR_NORTH;
}

// Equivalent to HGSS's (6,3) north-facing check in the 10x11 chamber crop.
// Only selects the field reaction; it neither consumes an item nor saves state.
bool32 Crossroads_AlphShouldUseWaterStone(void)
{
    if (gSpecialVar_ItemId != ITEM_WATER_STONE)
        return FALSE;
    return AlphFacingNorthWall(MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER);
}

bool32 Crossroads_AlphShouldUseEscapeRope(void)
{
    return AlphFacingNorthWall(MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER);
}

bool32 Crossroads_AlphShouldUseFlash(void)
{
    // Flash itself still needs the Hive Badge. The wall stays shut until that
    // badge is earned; this check never grants a badge or a field move.
    return FlagGet(FLAG_BADGE02_GET) && AlphFacingNorthWall(MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER);
}

static bool32 AlphIsReturnMap(u8 group, u8 num)
{
    return (group == MAP_GROUP(MAP_RUINS_OF_ALPH) && num == MAP_NUM(MAP_RUINS_OF_ALPH))
        || (group == MAP_GROUP(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET) && num == MAP_NUM(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET))
        || (group == MAP_GROUP(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET) && num == MAP_NUM(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET));
}

static void AlphSetReturn(u16 map, u8 warpId, s16 x, s16 y)
{
    SetDynamicWarpWithCoords(0, MAP_GROUP(map), MAP_NUM(map), warpId, x, y);
}

// Chamber exits use MAP_DYNAMIC so a cave-pocket visit still returns to the
// pocket, while an outdoor visit returns to the matching public door.
void Crossroads_AlphSetChamberReturn(void)
{
    u16 here = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    u8 lastGroup = gLastUsedWarp.mapGroup;
    u8 lastNum = gLastUsedWarp.mapNum;

    if (here == MAP_RUINS_OF_ALPH_NORTHEAST_CHAMBER)
    {
        AlphSetReturn(MAP_RUINS_OF_ALPH, 0, 20, 11);
        return;
    }
    if (here == MAP_RUINS_OF_ALPH_SOUTHEAST_CHAMBER)
    {
        AlphSetReturn(MAP_RUINS_OF_ALPH, 1, 20, 54);
        return;
    }
    if (here == MAP_RUINS_OF_ALPH_SOUTHWEST_CHAMBER)
    {
        if (lastGroup == MAP_GROUP(MAP_RUINS_OF_ALPH) && lastNum == MAP_NUM(MAP_RUINS_OF_ALPH))
            AlphSetReturn(MAP_RUINS_OF_ALPH, 10, 9, 54);
        else if (lastGroup == MAP_GROUP(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET) && lastNum == MAP_NUM(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET))
            AlphSetReturn(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET, 1, 7, 7);
        else if (!AlphIsReturnMap(gSaveBlock1Ptr->dynamicWarp.mapGroup, gSaveBlock1Ptr->dynamicWarp.mapNum))
            AlphSetReturn(MAP_RUINS_OF_ALPH_SOUTHWEST_POCKET, 1, 7, 7);
        return;
    }
    if (here == MAP_RUINS_OF_ALPH_NORTHWEST_CHAMBER)
    {
        if (lastGroup == MAP_GROUP(MAP_RUINS_OF_ALPH) && lastNum == MAP_NUM(MAP_RUINS_OF_ALPH))
            AlphSetReturn(MAP_RUINS_OF_ALPH, 11, 9, 34);
        else if (lastGroup == MAP_GROUP(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET) && lastNum == MAP_NUM(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET))
            AlphSetReturn(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET, 1, 5, 5);
        else if (!AlphIsReturnMap(gSaveBlock1Ptr->dynamicWarp.mapGroup, gSaveBlock1Ptr->dynamicWarp.mapNum))
            AlphSetReturn(MAP_RUINS_OF_ALPH_NORTHWEST_POCKET, 1, 5, 5);
    }
}
#endif

// HGSS checks only the player's party, and excludes eggs, but accepts fainted
// Ho-Oh. Do not use CheckPartyHasSpecies: that helper does not exclude eggs.
u16 Crossroads_AlphHasNonEggHoOh(void)
{
    u32 i;
    u8 count = CalculatePlayerPartyCount();
    for (i = 0; i < count; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (!GetMonData(mon, MON_DATA_IS_EGG) && GetMonData(mon, MON_DATA_SPECIES) == SPECIES_HO_OH)
            return TRUE;
    }
    return FALSE;
}
