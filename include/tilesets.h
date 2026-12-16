#ifndef GUARD_tilesets_H
#define GUARD_tilesets_H

extern const u32 gTilesetTiles_General[];
extern const u16 gTilesetPalettes_General[][16];

extern const struct Tileset *const gTilesetPointer_SecretBase;
extern const struct Tileset *const gTilesetPointer_SecretBaseRedCave;

extern const struct Tileset gTileset_Building;
extern const struct Tileset gTileset_BuildingFrlg;
extern const struct Tileset gTileset_BrendansMaysHouse;
extern const struct Tileset gTileset_GenericBuilding1;
extern const struct Tileset gTileset_General;
extern const struct Tileset gTileset_Petalburg;
extern const struct Tileset gTileset_Rustboro;
extern const struct Tileset gTileset_Fallarbor;
extern const struct Tileset gTileset_Mauville;
extern const struct Tileset gTileset_Slateport;
extern const struct Tileset gTileset_Dewford;
extern const struct Tileset gTileset_Lilycove;
extern const struct Tileset gTileset_Mossdeep;
extern const struct Tileset gTileset_Sootopolis;
extern const struct Tileset gTileset_EverGrande;
extern const struct Tileset gTileset_Pacifidlog;
extern const struct Tileset gTileset_PetalburgGym;
extern const struct Tileset gTileset_PokemonCenter;
extern const struct Tileset gTileset_InsideShip;
extern const struct Tileset gTileset_Fallarbor;
extern const struct Tileset gTileset_Shop;
extern const struct Tileset gTileset_Dewford;
extern const struct Tileset gTileset_BattleFrontier;
extern const struct Tileset gTileset_BattleFrontierOutsideWest;
extern const struct Tileset gTileset_BattleFrontierOutsideEast;
extern const struct Tileset gTileset_BattleArena;
extern const struct Tileset gTileset_BattleDome;
extern const struct Tileset gTileset_BattlePalace;
extern const struct Tileset gTileset_Slateport;
extern const struct Tileset gTileset_Mauville;
extern const struct Tileset gTileset_BattleFrontierOutsideWest;
extern const struct Tileset gTileset_BattleTent;
extern const struct Tileset gTileset_TrainerHill;
extern const struct Tileset gTileset_General_Frlg;
extern const struct Tileset gTileset_PalletTown;
extern const struct Tileset gTileset_ViridianCity;
extern const struct Tileset gTileset_PewterCity;
extern const struct Tileset gTileset_SaffronCity;
extern const struct Tileset gTileset_CeruleanCity;
extern const struct Tileset gTileset_LavenderTown;
extern const struct Tileset gTileset_VermilionCity;
extern const struct Tileset gTileset_CeladonCity;
extern const struct Tileset gTileset_FuchsiaCity;
extern const struct Tileset gTileset_CinnabarIsland;
extern const struct Tileset gTileset_SeviiIslands123;
extern const struct Tileset gTileset_SeviiIslands45;
extern const struct Tileset gTileset_SeviiIslands67;
extern const struct Tileset gTileset_DepartmentStore;
extern const struct Tileset gTileset_PokemonCenterFrlg;
extern const struct Tileset gTileset_SilphCo;
extern const struct Tileset gTileset_SSAnne;
extern const struct Tileset gTileset_SeaCottage;
extern const struct Tileset gTileset_TrainerTower;

extern const struct Tileset gTileset_WesternCity;
extern const struct Tileset gTileset_WesternInteriors;

// BEGIN OWNER EIGHT GYMS INTEGRATION
#if !IS_FRLG
extern const struct Tileset gTileset_BlGymEcruteakPrimary;
extern const struct Tileset gTileset_BlGymEcruteakSecondary;
extern const struct Tileset gTileset_BlGymOlivinePrimary;
extern const struct Tileset gTileset_BlGymOlivineSecondary;
extern const struct Tileset gTileset_BlGymVioletPrimary;
extern const struct Tileset gTileset_BlGymVioletSecondary;
extern const struct Tileset gTileset_BlGymAzaleaPrimary;
extern const struct Tileset gTileset_BlGymAzaleaSecondary;
extern const struct Tileset gTileset_BlGymGoldenrodPrimary;
extern const struct Tileset gTileset_BlGymGoldenrodSecondary;
extern const struct Tileset gTileset_BlGymCianwoodPrimary;
extern const struct Tileset gTileset_BlGymCianwoodSecondary;
extern const struct Tileset gTileset_BlGymMahoganyPrimary;
extern const struct Tileset gTileset_BlGymMahoganySecondary;
extern const struct Tileset gTileset_BlGymBlackthornPrimary;
extern const struct Tileset gTileset_BlGymBlackthornSecondary;
#endif
// END OWNER EIGHT GYMS INTEGRATION
// BEGIN HGSS VIOLET ORIGINAL ART
#if !IS_FRLG
extern const struct Tileset gTileset_HgssVioletPrimary;
extern const struct Tileset gTileset_HgssVioletSecondary;
extern const struct Tileset gTileset_HgssVioletRoutePrimary;
#endif
// END HGSS VIOLET ORIGINAL ART
// BEGIN ECRUTEAK NEUTRAL BUFFER
#if !IS_FRLG
extern const struct Tileset gTileset_HgssEcruteakBuffer;
#endif
// END ECRUTEAK NEUTRAL BUFFER
// BEGIN ECRUTEAK GATE BUFFER
#if !IS_FRLG
extern const struct Tileset gTileset_HgssEcruteakGateBuffer;
#endif
// END ECRUTEAK GATE BUFFER



// BEGIN OLIVINE LANDMARK INTERIORS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssOlivineLandmarks;
extern const struct Tileset gTileset_HgssOlivineLandmarkIndoor;
extern const struct Tileset gTileset_HgssOlivineLandmarkOutdoor;
#endif
// END OLIVINE LANDMARK INTERIORS

// BEGIN HGSS OLIVINE EXTERIORS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssOlivinePrimary;
extern const struct Tileset gTileset_HgssOlivineSecondary;
extern const struct Tileset gTileset_HgssOlivineCoastBuffer;
#endif
// END HGSS OLIVINE EXTERIORS
// BEGIN HGSS OLIVINE ROOMS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssOlivineHome;
extern const struct Tileset gTileset_HgssOlivineGym;
#endif
// END HGSS OLIVINE ROOMS
// BEGIN ECRUTEAK THEATER STAGE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssTheater;
#endif
// END ECRUTEAK THEATER STAGE
// BEGIN ECRUTEAK GATE INTERIOR ART
#if !IS_FRLG
extern const struct Tileset gTileset_HgssGateInterior;
#endif
// END ECRUTEAK GATE INTERIOR ART
// BEGIN HGSS CENTER BASEMENT
#if !IS_FRLG
extern const struct Tileset gTileset_HgssCenterBasement;
#endif
// END HGSS CENTER BASEMENT
// BEGIN HGSS COMMON MART PROPS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssMart;
#endif
// END HGSS COMMON MART PROPS
// BEGIN HGSS CENTER RECEPTION
#if !IS_FRLG
extern const struct Tileset gTileset_HgssCenterReception;
#endif
// END HGSS CENTER RECEPTION
// BEGIN ECRUTEAK TOWER DETAILS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssEcruteakTowerDetails;
#endif
// END ECRUTEAK TOWER DETAILS
// BEGIN HGSS OLIVINE LIGHTHOUSE VISUALS
#if !IS_FRLG
extern const struct Tileset gTileset_HgssOlivineLighthouse;
#endif
// END HGSS OLIVINE LIGHTHOUSE VISUALS
// BEGIN HGSS SS AQUA
#if !IS_FRLG
extern const struct Tileset gTileset_HgssSSAquaPrimary;
extern const struct Tileset gTileset_HgssSSAqua;
#endif
// END HGSS SS AQUA
// BEGIN HNS CHARCOAL KILN PRIVATE
#if !IS_FRLG
extern const struct Tileset gTileset_HnsCharcoalKiln;
#endif
// END HNS CHARCOAL KILN PRIVATE
// BEGIN HNS ROUTE33 PRIVATE SECONDARY
#if !IS_FRLG
extern const struct Tileset gTileset_HnsRoute33;
#endif
// END HNS ROUTE33 PRIVATE SECONDARY
// BEGIN HGSS UNION CAVE PRIVATE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssUnionCave;
#endif
// END HGSS UNION CAVE PRIVATE
// BEGIN HGSS RUINS PRIVATE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssRuinsPocket;
extern const struct Tileset gTileset_HgssRuinsChamber;
extern const struct Tileset gTileset_HgssRuinsHall;
#endif
// END HGSS RUINS PRIVATE
// BEGIN HGSS RUINS PUBLIC PRIVATE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssRuinsPublic;
#endif
// END HGSS RUINS PUBLIC PRIVATE
// BEGIN HGSS RUINS HIDDEN PRIVATE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssRuinsHiddenSecond;
extern const struct Tileset gTileset_HgssRuinsHiddenSouthwest;
extern const struct Tileset gTileset_HgssRuinsHiddenNorthwest;
#endif
// END HGSS RUINS HIDDEN PRIVATE
// BEGIN HGSS ROUTE32 LANDSCAPE
#if !IS_FRLG
extern const struct Tileset gTileset_HgssRoute32;
extern const struct Tileset gTileset_HgssRoute32Secondary;
#endif
// END HGSS ROUTE32 LANDSCAPE
// BEGIN HNS ROUTES 30 AND 31
#if !IS_FRLG
extern const struct Tileset gTileset_HnsRoutes30And31;
#endif
// END HNS ROUTES 30 AND 31
// BEGIN ROUTE 30 HOUSES
#if !IS_FRLG
extern const struct Tileset gTileset_JohtoRoute30ApricornHouse;
extern const struct Tileset gTileset_JohtoRoute30MrPokemonHouse;
#endif
// END ROUTE 30 HOUSES
// BEGIN ALPH RESEARCH CENTER
#if !IS_FRLG
extern const struct Tileset gTileset_AlphResearchLab;
#endif
// END ALPH RESEARCH CENTER
// BEGIN JOHTO ROUTE 29 GATE
#if !IS_FRLG
extern const struct Tileset gTileset_JohtoRoute29Gate;
#endif
// END JOHTO ROUTE 29 GATE
// BEGIN CHERRYGROVE HOMES
#if !IS_FRLG
extern const struct Tileset gTileset_CherrygroveCitySouthwestHouse;
extern const struct Tileset gTileset_CherrygroveCityGuideGentHouse;
extern const struct Tileset gTileset_CherrygroveCitySoutheastHouse;
#endif
// END CHERRYGROVE HOMES
// BEGIN HGSS NEW BARK
#if !IS_FRLG
extern const struct Tileset gTileset_HgssNewBarkTown;
extern const struct Tileset gTileset_HgssNewBarkLab;
extern const struct Tileset gTileset_HgssNewBarkHome;
#endif
// END HGSS NEW BARK
// BEGIN ROUTE36 GATE BUFFER
#if !IS_FRLG
extern const struct Tileset gTileset_HgssRoute36GateBuffer;
#endif
// END ROUTE36 GATE BUFFER
// BEGIN ALPH WORLD
#if !IS_FRLG
extern const struct Tileset gTileset_AlphWorld;
extern const struct Tileset gTileset_AlphWorldSecondary;
#endif
// END ALPH WORLD
// BEGIN LEDGER GOLDENROD
#if !IS_FRLG
extern const struct Tileset gTileset_LedgerGoldenrodDistrict;
extern const struct Tileset gTileset_LedgerGoldenrodInterior;
#endif
// END LEDGER GOLDENROD
// BEGIN LEDGER MOUNTAIN
#if !IS_FRLG
extern const struct Tileset gTileset_LedgerMountain;
#endif
// END LEDGER MOUNTAIN
// BEGIN LEDGER ATHLETICS
#if !IS_FRLG
extern const struct Tileset gTileset_LedgerAthleticGrounds;
extern const struct Tileset gTileset_LedgerAthleticInterior;
#endif
// END LEDGER ATHLETICS
// BEGIN LEDGER COAST EDGE
#if !IS_FRLG
extern const struct Tileset gTileset_LedgerCoastEdge;
#endif
// END LEDGER COAST EDGE
#endif //GUARD_tilesets_H
