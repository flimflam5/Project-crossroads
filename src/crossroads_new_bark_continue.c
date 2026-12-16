#include "global.h"
#include "crossroads_continue.h"
#include "event_object_movement.h"
#include "constants/layouts.h"

// The four old town/lab/residence/workshop layout IDs remain valid in the
// table. Cold Continue detects their replacements before reading old sprites.
static EWRAM_DATA bool8 sRefreshNewBarkResidents = FALSE;

bool32 Crossroads_IsNewBarkLayout(u16 layout)
{
    switch (layout)
    {
    case LAYOUT_HGSS_NEW_BARK_TOWN:
    case LAYOUT_HGSS_NEW_BARK_LAB:
    case LAYOUT_HGSS_NEW_BARK_TOWN_RESIDENCE:
    case LAYOUT_HGSS_NEW_BARK_TOWN_WORKSHOP:
    case LAYOUT_HGSS_NEW_BARK_LAB_2_F:
    case LAYOUT_HGSS_NEW_BARK_TOWN_NEIGHBOR_HOUSE:
    case LAYOUT_HGSS_NEW_BARK_TOWN_NEIGHBOR_HOUSE_2_F:
    case LAYOUT_HGSS_NEW_BARK_TOWN_RESIDENCE_2_F:
        return TRUE;
    default:
        return FALSE;
    }
}

void Crossroads_MigrateNewBarkResidents(void)
{
    u32 i;
    sRefreshNewBarkResidents = FALSE;
    if (!Crossroads_IsNewBarkLayout(gMapHeader.mapLayoutId)
     || gMapHeader.mapLayoutId == gSaveBlock1Ptr->mapLayoutId)
        return;
    // On a pre-reconstruction save the object slots can now represent other
    // people, such as the laboratory assistant or the rest-service resident.
    // The engine reloads the new templates before the normal field respawn.
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        if (!gObjectEvents[i].isPlayer)
            gObjectEvents[i].active = FALSE;
        if (!gSaveBlock1Ptr->objectEvents[i].isPlayer)
            gSaveBlock1Ptr->objectEvents[i].active = FALSE;
    }
    sRefreshNewBarkResidents = TRUE;
}

void Crossroads_RefreshNewBarkResidents(void)
{
    if (sRefreshNewBarkResidents)
    {
        sRefreshNewBarkResidents = FALSE;
        TrySpawnObjectEvents(0, 0);
    }
}
