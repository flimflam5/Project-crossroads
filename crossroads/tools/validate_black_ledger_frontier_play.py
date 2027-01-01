#!/usr/bin/env python3
"""Source checks for the five Johto Frontier competitions."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return (ROOT / path).read_text()


def main():
    frontier = read("crossroads/scripts/black_ledger_frontier.inc")
    source = read("src/black_ledger_frontier.c")
    battle = read("src/battle_setup.c")
    save = read("src/load_save.c")
    overworld = read("src/overworld.c")
    vars_h = read("include/constants/vars.h")

    hosts = {
        "FrontierBattleFactory": "BlackLedgerFrontier_Factory",
        "FrontierBattleHall": "BlackLedgerFrontier_Hall",
        "FrontierBattleArcade": "BlackLedgerFrontier_Arcade",
        "FrontierBattleCastle": "BlackLedgerFrontier_Castle",
        "FrontierBattleTower": "BlackLedgerFrontier_Tower",
    }
    for name, script in hosts.items():
        assert script in read(f"data/maps/{name}/map.json"), name

    for token in (
        "trainerbattle_single TRAINER_CROSSROADS_STEEL_STUDENT",
        "BlackLedgerFrontier_BeginTower",
        "BlackLedgerFrontier_BeginFactory",
        "BlackLedgerFrontier_BeginHall",
        "BlackLedgerFrontier_BeginArcade",
        "BlackLedgerFrontier_BeginCastle",
        "BlackLedgerFrontier_FactorySwap",
        "BlackLedgerFrontier_CastleBuyPotion",
        "BlackLedgerFrontier_ApplyArcadeWeather",
        "BlackLedgerFrontier_GiveReward",
    ):
        assert token in frontier, token

    assert "sLengths[FACILITY_COUNT] = {7, 7, 3, 3, 3}" in source
    assert "BlackLedgerFrontier_FillOpponentParty" in battle
    assert "VAR_UNUSED_0x40FE" in source
    assert "VAR_UNUSED_0x40FF" in vars_h
    assert "BlackLedgerFrontier_StowRentalsForSave" in source
    assert "BlackLedgerFrontier_RestoreRentalsAfterSave" in source
    assert "BlackLedgerFrontier_RecoverAfterLoad" in source
    assert "BlackLedgerFrontier_StowRentalsForSave" in save
    assert "BlackLedgerFrontier_RestoreRentalsAfterSave" in save
    assert "BlackLedgerFrontier_RecoverAfterLoad" in overworld
    print("Frontier Tower, Factory, Hall, Arcade and Castle competitions PASS")


if __name__ == "__main__":
    main()
