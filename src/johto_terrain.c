#include "global.h"
#include "bg.h"
#include "fieldmap.h"
#include "field_weather.h"
#include "johto_terrain.h"
#include "overworld.h"
#include "palette.h"
#include "constants/layouts.h"

// Layout-local character ranges. They replace unused graphics, never the
// metatile data consulted by movement, script, encounter or save code.
struct TerrainRange
{
    u16 slot;
    u16 count;
    const u32 *tiles;
};

struct TerrainPalette
{
    u16 slot;
    const u16 *colors;
};

struct TerrainLayout
{
    const u16 *grid;
    const struct TerrainRange *ranges;
    const struct TerrainPalette *palettes;
    u16 width, height;
    u8 numRanges, numPalettes;
};

#include "data/johto_terrain.h"

static const struct TerrainLayout *TerrainForLayout(const struct MapLayout *layout)
{
    u16 id = gMapHeader.mapLayoutId;
    if (id >= ARRAY_COUNT(sJohtoTerrain) || !sJohtoTerrain[id].grid
     || layout != gMapHeader.mapLayout || layout != GetMapLayout(id))
        return NULL;

    return &sJohtoTerrain[id];
}

void Johto_LoadTerrainTiles(const struct MapLayout *layout)
{
    const struct TerrainLayout *terrain = TerrainForLayout(layout);
    u32 i;
    if (terrain == NULL)
        return;

    // Queue after the engine's secondary load, including on a connection.
    for (i = 0; i < terrain->numRanges; i++)
    {
        const struct TerrainRange *r = &terrain->ranges[i];
        LoadBgTiles(2, r->tiles, r->count * TILE_SIZE_4BPP, r->slot);
    }
}

void Johto_LoadTerrainPalettes(const struct MapLayout *layout, bool8 skipFaded)
{
    const struct TerrainLayout *terrain = TerrainForLayout(layout);
    u32 i;
    if (terrain == NULL)
        return;

    for (i = 0; i < terrain->numPalettes; i++)
    {
        const struct TerrainPalette *pal = &terrain->palettes[i];
        if (skipFaded)
        {
            CpuCopy16(pal->colors, &gPlttBufferUnfaded[pal->slot * 16], PLTT_SIZE_4BPP);
            // A walk-in normally refreshes only the secondary range.
            // Azalea borrows an unused primary slot shared with Route 33.
            if (pal->slot < GetNumPalsInPrimary(layout))
                ApplyWeatherColorMapToPals(pal->slot, 1);
        }
        else
            LoadPalette(pal->colors, pal->slot * 16, PLTT_SIZE_4BPP);
    }
}

const u16 *Johto_GetTerrain(const struct MapLayout *layout, int x, int y, u16 metatile)
{
    const struct TerrainLayout *terrain = TerrainForLayout(layout);
    u16 index;
    const u16 *block;
    if (terrain == NULL || (unsigned)x >= terrain->width || (unsigned)y >= terrain->height)
        return NULL;

    // Coordinates include the engine's connection buffer. If a script
    // changes a cell, immediately fall back to the live map graphics.
    index = terrain->grid[x + y * terrain->width];
    if (!index)
        return NULL;

    block = &sTerrainBlocks[(index - 1) * (1 + NUM_TILES_PER_METATILE)];
    return block[0] == metatile ? block + 1 : NULL;
}
