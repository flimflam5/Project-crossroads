#ifndef GUARD_BLACK_LEDGER_SAFARI_H
#define GUARD_BLACK_LEDGER_SAFARI_H

bool8 BlackLedgerSafari_TryWildEncounter(u16 curMetatileBehavior, u16 prevMetatileBehavior);
bool8 BlackLedgerSafari_HandleStep(void);
bool8 BlackLedgerSafari_HandleRetirePrompt(void);
bool8 BlackLedgerSafari_HandleOutOfBalls(bool8 midBattle);
bool8 BlackLedgerSafari_IsActiveSession(void);

void BlackLedgerSafari_StartClassic(void);
void BlackLedgerSafari_StartTimed(void);
void BlackLedgerSafari_StartField(void);
void BlackLedgerSafari_StartQuiet(void);
void BlackLedgerSafari_Retire(void);
void BlackLedgerSafari_GetMode(void);
void BlackLedgerSafari_SetHabitat(void);
void BlackLedgerSafari_GetHabitatSetup(void);
void BlackLedgerSafari_CycleHabitatSetup(void);
void BlackLedgerSafari_CanAffordFee(void);

#endif // GUARD_BLACK_LEDGER_SAFARI_H
