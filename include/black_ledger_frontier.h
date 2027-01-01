#ifndef GUARD_BLACK_LEDGER_FRONTIER_H
#define GUARD_BLACK_LEDGER_FRONTIER_H

void BlackLedgerFrontier_FillOpponentParty(struct Pokemon *party);
bool8 BlackLedgerFrontier_IsChallengeBattle(void);
void BlackLedgerFrontier_StowRentalsForSave(void);
void BlackLedgerFrontier_RestoreRentalsAfterSave(void);
void BlackLedgerFrontier_RecoverAfterLoad(void);

void BlackLedgerFrontier_BeginTower(void);
void BlackLedgerFrontier_BeginFactory(void);
void BlackLedgerFrontier_BeginHall(void);
void BlackLedgerFrontier_BeginArcade(void);
void BlackLedgerFrontier_BeginCastle(void);
void BlackLedgerFrontier_PrepareBattle(void);
void BlackLedgerFrontier_DidWin(void);
void BlackLedgerFrontier_Advance(void);
void BlackLedgerFrontier_Finish(void);
void BlackLedgerFrontier_Abort(void);
void BlackLedgerFrontier_GetRound(void);
void BlackLedgerFrontier_GetLength(void);
void BlackLedgerFrontier_GetBest(void);
void BlackLedgerFrontier_SetHallType(void);
void BlackLedgerFrontier_SetArcadeWeather(void);
void BlackLedgerFrontier_ApplyArcadeWeather(void);
void BlackLedgerFrontier_CastlePoints(void);
void BlackLedgerFrontier_CastleBuyPotion(void);
void BlackLedgerFrontier_CastleBuyHeal(void);
void BlackLedgerFrontier_FactorySwap(void);
void BlackLedgerFrontier_HasParty(void);
void BlackLedgerFrontier_GiveReward(void);

#endif // GUARD_BLACK_LEDGER_FRONTIER_H
