#ifndef GUARD_JOHTO_TERRAIN_H
#define GUARD_JOHTO_TERRAIN_H

struct MapLayout;

void Johto_LoadTerrainTiles(const struct MapLayout *layout);
void Johto_LoadTerrainPalettes(const struct MapLayout *layout, bool8 skipFaded);
const u16 *Johto_GetTerrain(const struct MapLayout *layout, int x, int y, u16 metatile);

#endif
