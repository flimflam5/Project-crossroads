#include "global.h"
#include "battle.h"
#include "black_ledger_frontier.h"
#include "event_data.h"
#include "field_weather.h"
#include "item.h"
#include "money.h"
#include "pokemon.h"
#include "random.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "constants/weather.h"

enum {
    FACILITY_TOWER = 0,
    FACILITY_FACTORY = 1,
    FACILITY_HALL = 2,
    FACILITY_ARCADE = 3,
    FACILITY_CASTLE = 4,
    FACILITY_COUNT = 5,
};

struct FrontierMon
{
    u16 species;
    u8 level;
    u16 move1;
    u16 move2;
    u16 move3;
    u16 move4;
};

static EWRAM_DATA u8 sFacility = 0;
static EWRAM_DATA u8 sRound = 0;
static EWRAM_DATA u8 sLength = 0;
static EWRAM_DATA u8 sActive = FALSE;
static EWRAM_DATA u8 sCastlePoints = 0;
static EWRAM_DATA u8 sHallType = 0;
static EWRAM_DATA u8 sArcadeWeather = 0;
static EWRAM_DATA u8 sFactoryRental = FALSE;
static EWRAM_DATA struct Pokemon sPartyBackup[PARTY_SIZE] = {0};
static EWRAM_DATA u8 sPartyBackupCount = 0;
static EWRAM_DATA struct Pokemon sRentalHold[PARTY_SIZE] = {0};
static EWRAM_DATA u8 sRentalHoldCount = 0;
static EWRAM_DATA u8 sRentalsStowedForSave = FALSE;

static const u8 sLengths[FACILITY_COUNT] = {7, 7, 3, 3, 3};

static const struct FrontierMon sTowerTeams[][3] = {
    {{SPECIES_FURRET, 28, MOVE_HEADBUTT, MOVE_QUICK_ATTACK, MOVE_DEFENSE_CURL, MOVE_NONE},
     {SPECIES_FEAROW, 28, MOVE_PECK, MOVE_PURSUIT, MOVE_GROWL, MOVE_NONE},
     {SPECIES_BAYLEEF, 29, MOVE_RAZOR_LEAF, MOVE_REFLECT, MOVE_POISON_POWDER, MOVE_NONE}},
    {{SPECIES_QUILAVA, 30, MOVE_EMBER, MOVE_QUICK_ATTACK, MOVE_SMOKESCREEN, MOVE_NONE},
     {SPECIES_FLAAFFY, 30, MOVE_THUNDER_SHOCK, MOVE_THUNDER_WAVE, MOVE_TAKE_DOWN, MOVE_NONE},
     {SPECIES_AZUMARILL, 30, MOVE_WATER_GUN, MOVE_ROLLOUT, MOVE_DEFENSE_CURL, MOVE_NONE}},
    {{SPECIES_HAUNTER, 31, MOVE_SHADOW_BALL, MOVE_HYPNOSIS, MOVE_CURSE, MOVE_NONE},
     {SPECIES_SUDOWOODO, 31, MOVE_ROCK_THROW, MOVE_MIMIC, MOVE_LOW_KICK, MOVE_NONE},
     {SPECIES_GRANBULL, 31, MOVE_BITE, MOVE_CHARM, MOVE_HEADBUTT, MOVE_NONE}},
    {{SPECIES_MAGNETON, 32, MOVE_THUNDERBOLT, MOVE_SONIC_BOOM, MOVE_THUNDER_WAVE, MOVE_NONE},
     {SPECIES_PILOSWINE, 32, MOVE_ICE_SHARD, MOVE_TAKE_DOWN, MOVE_MUD_SLAP, MOVE_NONE},
     {SPECIES_XATU, 32, MOVE_PSYBEAM, MOVE_CONFUSE_RAY, MOVE_NIGHT_SHADE, MOVE_NONE}},
    {{SPECIES_HERACROSS, 33, MOVE_HORN_ATTACK, MOVE_COUNTER, MOVE_FURY_ATTACK, MOVE_NONE},
     {SPECIES_MANTINE, 33, MOVE_WING_ATTACK, MOVE_BUBBLE_BEAM, MOVE_CONFUSE_RAY, MOVE_NONE},
     {SPECIES_HOUNDOOM, 33, MOVE_BITE, MOVE_EMBER, MOVE_ROAR, MOVE_NONE}},
    {{SPECIES_AMPHAROS, 34, MOVE_THUNDERBOLT, MOVE_THUNDER_WAVE, MOVE_HEADBUTT, MOVE_NONE},
     {SPECIES_SLOWBRO, 34, MOVE_CONFUSION, MOVE_WATER_GUN, MOVE_DISABLE, MOVE_NONE},
     {SPECIES_SCIZOR, 34, MOVE_METAL_CLAW, MOVE_QUICK_ATTACK, MOVE_PURSUIT, MOVE_NONE}},
    {{SPECIES_TYPHLOSION, 35, MOVE_FLAME_WHEEL, MOVE_SWIFT, MOVE_SMOKESCREEN, MOVE_NONE},
     {SPECIES_FERALIGATR, 35, MOVE_WATER_GUN, MOVE_BITE, MOVE_SCARY_FACE, MOVE_NONE},
     {SPECIES_MEGANIUM, 35, MOVE_RAZOR_LEAF, MOVE_BODY_SLAM, MOVE_REFLECT, MOVE_NONE}},
};

static const struct FrontierMon sFactoryRentals[][3] = {
    {{SPECIES_QUILAVA, 30, MOVE_EMBER, MOVE_QUICK_ATTACK, MOVE_SMOKESCREEN, MOVE_NONE},
     {SPECIES_BAYLEEF, 30, MOVE_RAZOR_LEAF, MOVE_REFLECT, MOVE_SYNTHESIS, MOVE_NONE},
     {SPECIES_CROCONAW, 30, MOVE_WATER_GUN, MOVE_BITE, MOVE_SCARY_FACE, MOVE_NONE}},
    {{SPECIES_FLAAFFY, 30, MOVE_THUNDER_SHOCK, MOVE_THUNDER_WAVE, MOVE_TAKE_DOWN, MOVE_NONE},
     {SPECIES_SUDOWOODO, 30, MOVE_ROCK_THROW, MOVE_LOW_KICK, MOVE_MIMIC, MOVE_NONE},
     {SPECIES_HAUNTER, 30, MOVE_SHADOW_BALL, MOVE_HYPNOSIS, MOVE_CURSE, MOVE_NONE}},
};

static const struct FrontierMon sHallTeams[][3] = {
    {{SPECIES_MACHOKE, 30, MOVE_KARATE_CHOP, MOVE_SEISMIC_TOSS, MOVE_FOCUS_ENERGY, MOVE_NONE},
     {SPECIES_PRIMEAPE, 30, MOVE_KARATE_CHOP, MOVE_FURY_SWIPES, MOVE_SCREECH, MOVE_NONE},
     {SPECIES_HITMONTOP, 31, MOVE_ROLLING_KICK, MOVE_QUICK_ATTACK, MOVE_FOCUS_ENERGY, MOVE_NONE}},
    {{SPECIES_FEAROW, 30, MOVE_DRILL_PECK, MOVE_PURSUIT, MOVE_GROWL, MOVE_NONE},
     {SPECIES_NOCTOWL, 30, MOVE_PECK, MOVE_CONFUSION, MOVE_REFLECT, MOVE_NONE},
     {SPECIES_SKARMORY, 31, MOVE_WING_ATTACK, MOVE_STEEL_WING, MOVE_LEER, MOVE_NONE}},
    {{SPECIES_HAUNTER, 30, MOVE_SHADOW_BALL, MOVE_HYPNOSIS, MOVE_CURSE, MOVE_NONE},
     {SPECIES_MISDREAVUS, 30, MOVE_SHADOW_BALL, MOVE_CONFUSE_RAY, MOVE_PSYBEAM, MOVE_NONE},
     {SPECIES_GENGAR, 31, MOVE_SHADOW_BALL, MOVE_HYPNOSIS, MOVE_NIGHT_SHADE, MOVE_NONE}},
    {{SPECIES_MAGNETON, 30, MOVE_THUNDERBOLT, MOVE_SONIC_BOOM, MOVE_THUNDER_WAVE, MOVE_NONE},
     {SPECIES_STEELIX, 30, MOVE_IRON_TAIL, MOVE_ROCK_THROW, MOVE_SCREECH, MOVE_NONE},
     {SPECIES_SCIZOR, 31, MOVE_METAL_CLAW, MOVE_QUICK_ATTACK, MOVE_PURSUIT, MOVE_NONE}},
};

static const struct FrontierMon sArcadeTeams[][3] = {
    {{SPECIES_VULPIX, 28, MOVE_EMBER, MOVE_CONFUSE_RAY, MOVE_QUICK_ATTACK, MOVE_NONE},
     {SPECIES_GROWLITHE, 28, MOVE_EMBER, MOVE_BITE, MOVE_LEER, MOVE_NONE},
     {SPECIES_MAGCARGO, 29, MOVE_EMBER, MOVE_ROCK_THROW, MOVE_AMNESIA, MOVE_NONE}},
    {{SPECIES_POLIWHIRL, 28, MOVE_WATER_GUN, MOVE_HYPNOSIS, MOVE_BODY_SLAM, MOVE_NONE},
     {SPECIES_LANTURN, 28, MOVE_WATER_GUN, MOVE_THUNDER_WAVE, MOVE_CONFUSE_RAY, MOVE_NONE},
     {SPECIES_QUAGSIRE, 29, MOVE_WATER_GUN, MOVE_SLAM, MOVE_AMNESIA, MOVE_NONE}},
    {{SPECIES_SANDSLASH, 28, MOVE_SLASH, MOVE_SAND_ATTACK, MOVE_POISON_STING, MOVE_NONE},
     {SPECIES_DONPHAN, 28, MOVE_ROLLOUT, MOVE_DEFENSE_CURL, MOVE_HORN_ATTACK, MOVE_NONE},
     {SPECIES_PUPITAR, 29, MOVE_BITE, MOVE_ROCK_THROW, MOVE_SCREECH, MOVE_NONE}},
    {{SPECIES_PILOSWINE, 28, MOVE_ICE_SHARD, MOVE_MUD_SLAP, MOVE_TAKE_DOWN, MOVE_NONE},
     {SPECIES_DELIBIRD, 28, MOVE_PRESENT, MOVE_ICE_SHARD, MOVE_QUICK_ATTACK, MOVE_NONE},
     {SPECIES_SNEASEL, 29, MOVE_ICY_WIND, MOVE_FEINT_ATTACK, MOVE_SCREECH, MOVE_NONE}},
};

static const struct FrontierMon sCastleTeams[][3] = {
    {{SPECIES_NOCTOWL, 29, MOVE_PECK, MOVE_CONFUSION, MOVE_REFLECT, MOVE_NONE},
     {SPECIES_LEDIAN, 29, MOVE_COMET_PUNCH, MOVE_MACH_PUNCH, MOVE_REFLECT, MOVE_NONE},
     {SPECIES_ARIADOS, 30, MOVE_NIGHT_SHADE, MOVE_POISON_STING, MOVE_SCARY_FACE, MOVE_NONE}},
    {{SPECIES_ELECTABUZZ, 30, MOVE_THUNDER_PUNCH, MOVE_QUICK_ATTACK, MOVE_THUNDER_WAVE, MOVE_NONE},
     {SPECIES_MAGMAR, 30, MOVE_FIRE_PUNCH, MOVE_SMOKESCREEN, MOVE_CONFUSE_RAY, MOVE_NONE},
     {SPECIES_JYNX, 31, MOVE_ICE_PUNCH, MOVE_CONFUSION, MOVE_LOVELY_KISS, MOVE_NONE}},
    {{SPECIES_URSARING, 31, MOVE_SLASH, MOVE_FAINT_ATTACK, MOVE_REST, MOVE_NONE},
     {SPECIES_HOUNDOOM, 31, MOVE_BITE, MOVE_EMBER, MOVE_ROAR, MOVE_NONE},
     {SPECIES_KINGDRA, 32, MOVE_WATER_GUN, MOVE_TWISTER, MOVE_SMOKESCREEN, MOVE_NONE}},
};

static void GiveMonMoves(struct Pokemon *mon, const struct FrontierMon *spec)
{
    u16 moves[4] = {spec->move1, spec->move2, spec->move3, spec->move4};
    u8 i;

    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, moves[i], i);
}

static void FillFromTeam(struct Pokemon *party, const struct FrontierMon *team)
{
    u8 i;

    ZeroEnemyPartyMons();
    for (i = 0; i < 3; i++)
    {
        CreateMon(&party[i], team[i].species, team[i].level, 0, OTID_STRUCT_PLAYER_ID);
        GiveMonInitialMoveset(&party[i]);
        GiveMonMoves(&party[i], &team[i]);
    }
}

static u8 BestStreak(u8 facility)
{
    return (VarGet(VAR_UNUSED_0x40FE) >> (facility * 3)) & 7;
}

static void RecordStreak(u8 facility, u8 streak)
{
    u16 packed = VarGet(VAR_UNUSED_0x40FE);
    u8 shift = facility * 3;
    if (streak > 7)
        streak = 7;
    if (streak > BestStreak(facility))
    {
        packed &= ~(7 << shift);
        packed |= streak << shift;
        VarSet(VAR_UNUSED_0x40FE, packed);
    }
}

static void BackupAndGiveRentals(void)
{
    u8 i;
    const struct FrontierMon *rentals = sFactoryRentals[0];

    sPartyBackupCount = gPartiesCount[B_TRAINER_PLAYER];
    for (i = 0; i < PARTY_SIZE; i++)
        sPartyBackup[i] = gParties[B_TRAINER_PLAYER][i];

    ZeroPlayerPartyMons();
    for (i = 0; i < 3; i++)
    {
        CreateMon(&gParties[B_TRAINER_PLAYER][i], rentals[i].species, rentals[i].level, 0, OTID_STRUCT_PLAYER_ID);
        GiveMonInitialMoveset(&gParties[B_TRAINER_PLAYER][i]);
        GiveMonMoves(&gParties[B_TRAINER_PLAYER][i], &rentals[i]);
    }
    CalculatePlayerPartyCount();
    sFactoryRental = TRUE;
    VarSet(VAR_UNUSED_0x40FF, 1);
}

static void RestoreParty(void)
{
    u8 i;

    if (!sFactoryRental && VarGet(VAR_UNUSED_0x40FF) == 0)
        return;
    if (sPartyBackupCount == 0)
    {
        // The original party lives in RAM. After a reset that backup is gone,
        // so a save written by this ROM already holds the real party.
        sFactoryRental = FALSE;
        sRentalsStowedForSave = FALSE;
        VarSet(VAR_UNUSED_0x40FF, 0);
        return;
    }
    for (i = 0; i < PARTY_SIZE; i++)
        gParties[B_TRAINER_PLAYER][i] = sPartyBackup[i];
    gPartiesCount[B_TRAINER_PLAYER] = sPartyBackupCount;
    CalculatePlayerPartyCount();
    sFactoryRental = FALSE;
    sRentalsStowedForSave = FALSE;
    VarSet(VAR_UNUSED_0x40FF, 0);
}

void BlackLedgerFrontier_StowRentalsForSave(void)
{
    u8 i;

    if (!sFactoryRental || sPartyBackupCount == 0 || sRentalsStowedForSave)
        return;

    sRentalHoldCount = gPartiesCount[B_TRAINER_PLAYER];
    for (i = 0; i < PARTY_SIZE; i++)
        sRentalHold[i] = gParties[B_TRAINER_PLAYER][i];

    for (i = 0; i < PARTY_SIZE; i++)
        gParties[B_TRAINER_PLAYER][i] = sPartyBackup[i];
    gPartiesCount[B_TRAINER_PLAYER] = sPartyBackupCount;
    CalculatePlayerPartyCount();
    sRentalsStowedForSave = TRUE;
}

void BlackLedgerFrontier_RestoreRentalsAfterSave(void)
{
    u8 i;

    if (!sRentalsStowedForSave)
        return;

    for (i = 0; i < PARTY_SIZE; i++)
        gParties[B_TRAINER_PLAYER][i] = sRentalHold[i];
    gPartiesCount[B_TRAINER_PLAYER] = sRentalHoldCount;
    CalculatePlayerPartyCount();
    sRentalsStowedForSave = FALSE;
}

void BlackLedgerFrontier_RecoverAfterLoad(void)
{
    // Continue cannot resume a Factory run: round state is not saved.
    // Saves from this ROM already contain the original party.
    sActive = FALSE;
    sFactoryRental = FALSE;
    sPartyBackupCount = 0;
    sRentalsStowedForSave = FALSE;
    if (VarGet(VAR_UNUSED_0x40FF) != 0)
        VarSet(VAR_UNUSED_0x40FF, 0);
}

bool8 BlackLedgerFrontier_IsChallengeBattle(void)
{
    return sActive;
}

void BlackLedgerFrontier_FillOpponentParty(struct Pokemon *party)
{
    u8 round = sRound;
    if (!sActive)
        return;
    if (round >= sLength)
        round = sLength - 1;

    switch (sFacility)
    {
    case FACILITY_TOWER:
        FillFromTeam(party, sTowerTeams[round]);
        break;
    case FACILITY_FACTORY:
        FillFromTeam(party, sTowerTeams[(round + 2) % 7]);
        break;
    case FACILITY_HALL:
        FillFromTeam(party, sHallTeams[sHallType % 4]);
        break;
    case FACILITY_ARCADE:
        FillFromTeam(party, sArcadeTeams[sArcadeWeather % 4]);
        break;
    case FACILITY_CASTLE:
        FillFromTeam(party, sCastleTeams[round % 3]);
        break;
    }
}

static void BeginFacility(u8 facility)
{
    sFacility = facility;
    sRound = 0;
    sLength = sLengths[facility];
    sActive = TRUE;
    sCastlePoints = (facility == FACILITY_CASTLE) ? 30 : 0;
    gSpecialVar_Result = TRUE;
}

void BlackLedgerFrontier_BeginTower(void)
{
    BeginFacility(FACILITY_TOWER);
}

void BlackLedgerFrontier_BeginFactory(void)
{
    if (gPartiesCount[B_TRAINER_PLAYER] == 0)
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    BackupAndGiveRentals();
    BeginFacility(FACILITY_FACTORY);
}

void BlackLedgerFrontier_BeginHall(void)
{
    BeginFacility(FACILITY_HALL);
}

void BlackLedgerFrontier_BeginArcade(void)
{
    BeginFacility(FACILITY_ARCADE);
}

void BlackLedgerFrontier_BeginCastle(void)
{
    BeginFacility(FACILITY_CASTLE);
}

void BlackLedgerFrontier_PrepareBattle(void)
{
    // trainerbattle uses an existing reserved trainer slot; the party is replaced at battle start.
    gSpecialVar_Result = TRAINER_CROSSROADS_STEEL_STUDENT;
}

void BlackLedgerFrontier_DidWin(void)
{
    gSpecialVar_Result = (gBattleOutcome == B_OUTCOME_WON);
}

void BlackLedgerFrontier_Advance(void)
{
    if (sRound + 1 < sLength)
        sRound++;
    gSpecialVar_Result = sRound;
}

void BlackLedgerFrontier_Finish(void)
{
    if (sActive && sRound + 1 >= sLength)
        RecordStreak(sFacility, sLength);
    else if (sActive)
        RecordStreak(sFacility, sRound);
    RestoreParty();
    sActive = FALSE;
    SetSavedWeatherFromCurrMapHeader();
    DoCurrentWeather();
}

void BlackLedgerFrontier_Abort(void)
{
    RecordStreak(sFacility, sRound);
    RestoreParty();
    sActive = FALSE;
    SetSavedWeatherFromCurrMapHeader();
    DoCurrentWeather();
}

void BlackLedgerFrontier_GetRound(void)
{
    gSpecialVar_Result = sRound + 1;
}

void BlackLedgerFrontier_GetLength(void)
{
    gSpecialVar_Result = sLength;
}

void BlackLedgerFrontier_GetBest(void)
{
    gSpecialVar_Result = BestStreak(gSpecialVar_0x8004);
}

void BlackLedgerFrontier_SetHallType(void)
{
    sHallType = gSpecialVar_0x8004 % 4;
}

void BlackLedgerFrontier_SetArcadeWeather(void)
{
    sArcadeWeather = gSpecialVar_0x8004 % 4;
}

void BlackLedgerFrontier_ApplyArcadeWeather(void)
{
    static const u8 sWeather[] = {WEATHER_DROUGHT, WEATHER_RAIN, WEATHER_SANDSTORM, WEATHER_SNOW};
    SetSavedWeather(sWeather[sArcadeWeather % 4]);
    DoCurrentWeather();
}

void BlackLedgerFrontier_CastlePoints(void)
{
    gSpecialVar_Result = sCastlePoints;
}

void BlackLedgerFrontier_CastleBuyPotion(void)
{
    if (sCastlePoints < 8)
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    sCastlePoints -= 8;
    AddBagItem(ITEM_HYPER_POTION, 1);
    gSpecialVar_Result = TRUE;
}

void BlackLedgerFrontier_CastleBuyHeal(void)
{
    if (sCastlePoints < 10)
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    sCastlePoints -= 10;
    AddBagItem(ITEM_FULL_HEAL, 1);
    gSpecialVar_Result = TRUE;
}

void BlackLedgerFrontier_FactorySwap(void)
{
    u8 i;
    const struct FrontierMon *rentals = sFactoryRentals[1];

    if (!sFactoryRental)
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    ZeroPlayerPartyMons();
    for (i = 0; i < 3; i++)
    {
        CreateMon(&gParties[B_TRAINER_PLAYER][i], rentals[i].species, rentals[i].level, 0, OTID_STRUCT_PLAYER_ID);
        GiveMonInitialMoveset(&gParties[B_TRAINER_PLAYER][i]);
        GiveMonMoves(&gParties[B_TRAINER_PLAYER][i], &rentals[i]);
    }
    CalculatePlayerPartyCount();
    gSpecialVar_Result = TRUE;
}

void BlackLedgerFrontier_HasParty(void)
{
    gSpecialVar_Result = (gPartiesCount[B_TRAINER_PLAYER] > 0);
}

void BlackLedgerFrontier_GiveReward(void)
{
    u16 item = ITEM_NUGGET;
    if (sFacility == FACILITY_TOWER || sFacility == FACILITY_FACTORY)
        item = ITEM_RARE_CANDY;
    else
        item = ITEM_ULTRA_BALL;
    gSpecialVar_Result = AddBagItem(item, (sFacility == FACILITY_TOWER) ? 1 : 2);
    AddMoney(&gSaveBlock1Ptr->money, 1500 + (sFacility * 250));
}
