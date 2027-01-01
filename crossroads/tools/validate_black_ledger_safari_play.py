#!/usr/bin/env python3
"""Source checks for Safari capture modes, habitat watches and session exits."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HABITATS = (
    "SafariPlains", "SafariMeadow", "SafariSavannah", "SafariPeak",
    "SafariRockyBeach", "SafariForest", "SafariWetland", "SafariMarshland",
    "SafariDesert", "SafariWasteland", "SafariMountain", "SafariSwamp",
)


def read(path):
    return (ROOT / path).read_text()


def main():
    reception = read("data/maps/SafariReception/scripts.inc")
    safari = read("crossroads/scripts/black_ledger_safari.inc")
    source = read("src/black_ledger_safari.c")
    wild = read("src/wild_encounter.c")
    zone = read("src/safari_zone.c")
    vars_h = read("include/constants/vars.h")

    assert "goto BlackLedgerSafari_Clerk" in reception
    for token in (
        "BlackLedgerSafari_StartClassic",
        "BlackLedgerSafari_StartTimed",
        "BlackLedgerSafari_StartField",
        "BlackLedgerSafari_StartQuiet",
        "Classic Safari",
        "Timed Hunt",
        "Quiet Survey",
        "Field Battle",
        "MAP_SAFARI_RECEPTION",
    ):
        assert token in safari, token

    for index, name in enumerate(HABITATS):
        script = read(f"data/maps/{name}/scripts.inc")
        assert f"{name}_Visitor::" in script
        assert f"setvar VAR_0x8004, {index}" in script
        assert "goto BlackLedgerSafari_HabitatWarden" in script
        assert f"{name}_Directions::" in script

    for token in (
        "SETUP_NATIVE", "SETUP_LURE", "SETUP_RARE",
        "SAFARI_MODE_CLASSIC", "SAFARI_MODE_TIMED", "SAFARI_MODE_QUIET",
        "SPECIES_MILTANK", "SPECIES_SKARMORY", "SPECIES_WOOPER",
    ):
        assert token in source, token

    assert "BlackLedgerSafari_TryWildEncounter" in wild
    assert "BlackLedgerSafari_HandleStep" in zone or "BlackLedgerSafari_IsActiveSession" in zone
    assert "VAR_UNUSED_0x40FB" in vars_h
    assert "VAR_UNUSED_0x40FC" in source
    assert "VAR_UNUSED_0x40FD" in source
    print("Safari capture modes, twelve habitat watches and session exits PASS")


if __name__ == "__main__":
    main()
