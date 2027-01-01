#include "global.h"
#include "battle_setup.h"
#include "black_ledger_safari.h"
#include "event_data.h"
#include "field_player_avatar.h"
#include "metatile_behavior.h"
#include "money.h"
#include "overworld.h"
#include "pokemon.h"
#include "random.h"
#include "safari_zone.h"
#include "script.h"
#include "wild_encounter.h"
#include "constants/maps.h"
#include "constants/species.h"
#include "constants/vars.h"

#define SAFARI_FEE 500
#define DISTRICT_GROUP 77
#define HABITAT_FIRST 39
#define HABITAT_COUNT 12

enum {
    SAFARI_MODE_DEFAULT = 0,
    SAFARI_MODE_CLASSIC = 1,
    SAFARI_MODE_FIELD = 2,
    SAFARI_MODE_TIMED = 3,
    SAFARI_MODE_QUIET = 4,
};

enum {
    SETUP_NATIVE = 0,
    SETUP_LURE = 1,
    SETUP_RARE = 2,
};

struct SafariSlot
{
    u16 species;
    u8 minLevel;
    u8 maxLevel;
};

// Native, lure and rare tables. Each habitat has its own Johto roster.
static const struct SafariSlot sNative[HABITAT_COUNT][6] = {
    {{SPECIES_SENTRET, 14, 17}, {SPECIES_HOPPIP, 14, 16}, {SPECIES_MAREEP, 15, 18}, {SPECIES_GIRAFARIG, 16, 18}, {SPECIES_STANTLER, 16, 19}, {SPECIES_MILTANK, 18, 20}},
    {{SPECIES_SUNKERN, 13, 16}, {SPECIES_HOPPIP, 13, 16}, {SPECIES_FLAAFFY, 16, 18}, {SPECIES_BELLOSSOM, 17, 19}, {SPECIES_SKIPLOOM, 15, 17}, {SPECIES_SUNFLORA, 17, 19}},
    {{SPECIES_DODUO, 15, 18}, {SPECIES_GIRAFARIG, 16, 18}, {SPECIES_TAUROS, 17, 20}, {SPECIES_MILTANK, 18, 20}, {SPECIES_PONYTA, 16, 19}, {SPECIES_FEAROW, 17, 20}},
    {{SPECIES_NATU, 16, 19}, {SPECIES_SKARMORY, 18, 21}, {SPECIES_GLIGAR, 17, 20}, {SPECIES_FEAROW, 17, 20}, {SPECIES_MURKROW, 16, 19}, {SPECIES_XATU, 19, 21}},
    {{SPECIES_KRABBY, 15, 18}, {SPECIES_SHELLDER, 15, 18}, {SPECIES_CORSOLA, 16, 19}, {SPECIES_STARYU, 16, 19}, {SPECIES_CHINCHOU, 15, 18}, {SPECIES_SHUCKLE, 17, 20}},
    {{SPECIES_HOOTHOOT, 14, 17}, {SPECIES_PINECO, 14, 17}, {SPECIES_HERACROSS, 16, 19}, {SPECIES_AIPOM, 15, 18}, {SPECIES_BUTTERFREE, 15, 18}, {SPECIES_SCYTHER, 18, 20}},
    {{SPECIES_WOOPER, 14, 17}, {SPECIES_MARILL, 14, 17}, {SPECIES_YANMA, 16, 19}, {SPECIES_HOPPIP, 14, 16}, {SPECIES_PSYDUCK, 15, 18}, {SPECIES_POLIWAG, 14, 17}},
    {{SPECIES_WOOPER, 15, 18}, {SPECIES_QUAGSIRE, 17, 20}, {SPECIES_SLOWPOKE, 16, 19}, {SPECIES_MARILL, 15, 18}, {SPECIES_POLIWHIRL, 17, 19}, {SPECIES_GOLDUCK, 18, 20}},
    {{SPECIES_SANDSHREW, 15, 18}, {SPECIES_PHANPY, 15, 18}, {SPECIES_TRAPINCH, 16, 19}, {SPECIES_CUBONE, 16, 19}, {SPECIES_GLIGAR, 17, 20}, {SPECIES_DONPHAN, 18, 21}},
    {{SPECIES_GRIMER, 15, 18}, {SPECIES_KOFFING, 15, 18}, {SPECIES_SLUGMA, 16, 19}, {SPECIES_MAGCARGO, 18, 20}, {SPECIES_HOUNDOUR, 16, 19}, {SPECIES_MUK, 19, 21}},
    {{SPECIES_MACHOP, 16, 19}, {SPECIES_GEODUDE, 15, 18}, {SPECIES_ONIX, 17, 20}, {SPECIES_PHANPY, 16, 18}, {SPECIES_TEDDIURSA, 16, 19}, {SPECIES_URSARING, 19, 21}},
    {{SPECIES_GRIMER, 15, 18}, {SPECIES_WOOPER, 15, 18}, {SPECIES_GASTLY, 16, 19}, {SPECIES_MISDREAVUS, 17, 20}, {SPECIES_WEEPINBELL, 16, 19}, {SPECIES_MUK, 19, 21}},
};

static const struct SafariSlot sWater[HABITAT_COUNT][3] = {
    {{SPECIES_MARILL, 14, 17}, {SPECIES_POLIWAG, 14, 17}, {SPECIES_PSYDUCK, 15, 18}},
    {{SPECIES_MARILL, 14, 17}, {SPECIES_GOLDEEN, 14, 17}, {SPECIES_PSYDUCK, 15, 18}},
    {{SPECIES_MARILL, 15, 18}, {SPECIES_WOOPER, 15, 18}, {SPECIES_QUAGSIRE, 17, 20}},
    {{SPECIES_GOLDEEN, 16, 19}, {SPECIES_POLIWAG, 15, 18}, {SPECIES_SLOWPOKE, 16, 19}},
    {{SPECIES_TENTACOOL, 16, 19}, {SPECIES_CHINCHOU, 16, 19}, {SPECIES_MANTINE, 18, 21}},
    {{SPECIES_POLIWAG, 14, 17}, {SPECIES_PSYDUCK, 15, 18}, {SPECIES_SLOWPOKE, 16, 19}},
    {{SPECIES_WOOPER, 14, 17}, {SPECIES_MARILL, 14, 17}, {SPECIES_QWILFISH, 16, 19}},
    {{SPECIES_WOOPER, 15, 18}, {SPECIES_QUAGSIRE, 17, 20}, {SPECIES_SLOWPOKE, 16, 19}},
    {{SPECIES_WOOPER, 15, 18}, {SPECIES_MARILL, 15, 18}, {SPECIES_QUAGSIRE, 17, 20}},
    {{SPECIES_GRIMER, 15, 18}, {SPECIES_KOFFING, 15, 18}, {SPECIES_MUK, 18, 20}},
    {{SPECIES_GOLDEEN, 16, 19}, {SPECIES_MARILL, 15, 18}, {SPECIES_SLOWPOKE, 16, 19}},
    {{SPECIES_WOOPER, 15, 18}, {SPECIES_GRIMER, 15, 18}, {SPECIES_QUAGSIRE, 17, 20}},
};

extern const u8 BlackLedgerSafari_EventScript_TimesUp[];
extern const u8 BlackLedgerSafari_EventScript_OutOfBalls[];
extern const u8 BlackLedgerSafari_EventScript_OutOfBallsMidBattle[];
extern const u8 BlackLedgerSafari_EventScript_RetirePrompt[];

static bool8 IsHabitatMap(u8 *habitatOut)
{
    u8 group = gSaveBlock1Ptr->location.mapGroup;
    u8 num = gSaveBlock1Ptr->location.mapNum;

    if (group != DISTRICT_GROUP || num < HABITAT_FIRST || num >= HABITAT_FIRST + HABITAT_COUNT)
        return FALSE;
    if (habitatOut != NULL)
        *habitatOut = num - HABITAT_FIRST;
    return TRUE;
}

static u8 CurrentMode(void)
{
    u16 mode = VarGet(VAR_UNUSED_0x40FB);
    if (mode > SAFARI_MODE_QUIET)
        return SAFARI_MODE_DEFAULT;
    return mode;
}

static bool8 UsesSafariBalls(void)
{
    u8 mode = CurrentMode();
    return mode == SAFARI_MODE_CLASSIC || mode == SAFARI_MODE_TIMED;
}

static u8 HabitatSetup(u8 habitat)
{
    u16 packed = (habitat < 8) ? VarGet(VAR_UNUSED_0x40FC) : VarGet(VAR_UNUSED_0x40FD);
    u8 shift = (habitat & 7) * 2;
    return (packed >> shift) & 3;
}

static void SetHabitatSetup(u8 habitat, u8 setup)
{
    u16 var = (habitat < 8) ? VAR_UNUSED_0x40FC : VAR_UNUSED_0x40FD;
    u8 shift = (habitat & 7) * 2;
    u16 packed = VarGet(var);
    packed &= ~(3 << shift);
    packed |= (setup & 3) << shift;
    VarSet(var, packed);
}

static u8 EncounterChance(u8 setup, bool8 water)
{
    u8 mode = CurrentMode();
    u8 chance = water ? 8 : 12;

    if (mode == SAFARI_MODE_QUIET)
        chance = water ? 4 : 6;
    else if (mode == SAFARI_MODE_TIMED)
        chance = water ? 12 : 18;

    if (setup == SETUP_LURE)
        chance += 6;
    else if (setup == SETUP_RARE)
        chance = (chance > 4) ? chance - 4 : 2;
    return chance;
}

static void CreateSafariMon(u16 species, u8 minLevel, u8 maxLevel)
{
    u8 level = minLevel;
    if (maxLevel > minLevel)
        level += Random() % (maxLevel - minLevel + 1);
    CreateWildMon(species, level);
}

bool8 BlackLedgerSafari_IsActiveSession(void)
{
    return UsesSafariBalls() && GetSafariZoneFlag();
}

bool8 BlackLedgerSafari_TryWildEncounter(u16 curMetatileBehavior, u16 prevMetatileBehavior)
{
    u8 habitat;
    u8 setup;
    bool8 water;
    bool8 grass;
    bool8 openGround;
    const struct SafariSlot *slot;

    if (!IsHabitatMap(&habitat))
        return FALSE;
    if (CalculatePlayerPartyCount() == 0)
        return FALSE;

    water = MetatileBehavior_IsSurfableWaterOrUnderwater(curMetatileBehavior);
    grass = MetatileBehavior_IsTallGrass(curMetatileBehavior);
    // Peak, Mountain, Rocky Beach and Swamp have little or no tall grass.
    openGround = (!grass && !water && (habitat == 3 || habitat == 4 || habitat == 10 || habitat == 11)
                  && curMetatileBehavior == 0);
    if (!water && !grass && !openGround)
        return FALSE;
    if (prevMetatileBehavior != curMetatileBehavior)
        return FALSE;

    setup = HabitatSetup(habitat);
    if ((Random() % 100) >= EncounterChance(setup, water))
        return FALSE;

    if (water)
        slot = &sWater[habitat][Random() % 3];
    else if (setup == SETUP_RARE)
        slot = &sNative[habitat][4 + (Random() % 2)];
    else if (setup == SETUP_LURE)
        slot = &sNative[habitat][Random() % 3];
    else
        slot = &sNative[habitat][Random() % 6];

    CreateSafariMon(slot->species, slot->minLevel, slot->maxLevel);
    BattleSetup_StartWildBattle();
    return TRUE;
}

bool8 BlackLedgerSafari_HandleStep(void)
{
    if (!BlackLedgerSafari_IsActiveSession())
        return FALSE;

    if (gSafariZoneStepCounter > 0)
        gSafariZoneStepCounter--;
    if (gSafariZoneStepCounter == 0)
    {
        ScriptContext_SetupScript(BlackLedgerSafari_EventScript_TimesUp);
        return TRUE;
    }
    return FALSE;
}

bool8 BlackLedgerSafari_HandleRetirePrompt(void)
{
    if (!BlackLedgerSafari_IsActiveSession())
        return FALSE;
    ScriptContext_SetupScript(BlackLedgerSafari_EventScript_RetirePrompt);
    return TRUE;
}

bool8 BlackLedgerSafari_HandleOutOfBalls(bool8 midBattle)
{
    if (!BlackLedgerSafari_IsActiveSession() && !UsesSafariBalls())
        return FALSE;
    if (midBattle)
        ScriptContext_SetupScript(BlackLedgerSafari_EventScript_OutOfBallsMidBattle);
    else
        ScriptContext_SetupScript(BlackLedgerSafari_EventScript_OutOfBalls);
    return TRUE;
}

static void StartPaidSafari(u8 mode, u16 steps)
{
    if (!IsEnoughMoney(&gSaveBlock1Ptr->money, SAFARI_FEE))
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    RemoveMoney(&gSaveBlock1Ptr->money, SAFARI_FEE);
    EnterSafariMode();
    gSafariZoneStepCounter = steps;
    VarSet(VAR_UNUSED_0x40FB, mode);
    gSpecialVar_Result = TRUE;
}

void BlackLedgerSafari_StartClassic(void)
{
    StartPaidSafari(SAFARI_MODE_CLASSIC, 600);
}

void BlackLedgerSafari_StartTimed(void)
{
    StartPaidSafari(SAFARI_MODE_TIMED, 300);
}

void BlackLedgerSafari_StartField(void)
{
    if (GetSafariZoneFlag())
        ExitSafariMode();
    VarSet(VAR_UNUSED_0x40FB, SAFARI_MODE_FIELD);
    gSpecialVar_Result = TRUE;
}

void BlackLedgerSafari_StartQuiet(void)
{
    if (GetSafariZoneFlag())
        ExitSafariMode();
    VarSet(VAR_UNUSED_0x40FB, SAFARI_MODE_QUIET);
    gSpecialVar_Result = TRUE;
}

void BlackLedgerSafari_Retire(void)
{
    if (GetSafariZoneFlag())
        ExitSafariMode();
    VarSet(VAR_UNUSED_0x40FB, SAFARI_MODE_FIELD);
}

void BlackLedgerSafari_GetMode(void)
{
    gSpecialVar_Result = CurrentMode();
}

void BlackLedgerSafari_SetHabitat(void)
{
    // VAR_0x8004 already holds the habitat index from the map script.
}

void BlackLedgerSafari_GetHabitatSetup(void)
{
    u8 habitat = gSpecialVar_0x8004;
    if (habitat >= HABITAT_COUNT)
        habitat = 0;
    gSpecialVar_Result = HabitatSetup(habitat);
}

void BlackLedgerSafari_CycleHabitatSetup(void)
{
    u8 habitat = gSpecialVar_0x8004;
    u8 setup;

    if (habitat >= HABITAT_COUNT)
        habitat = 0;
    setup = HabitatSetup(habitat) + 1;
    if (setup > SETUP_RARE)
        setup = SETUP_NATIVE;
    SetHabitatSetup(habitat, setup);
    gSpecialVar_Result = setup;
}

void BlackLedgerSafari_CanAffordFee(void)
{
    gSpecialVar_Result = IsEnoughMoney(&gSaveBlock1Ptr->money, SAFARI_FEE);
}
