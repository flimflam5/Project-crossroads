SafariForest_MapScripts::
    .byte 0

SafariForest_Directions::
    msgbox SafariForest_Directions_Text, MSGBOX_SIGN
    end
SafariForest_Directions_Text:
    .string "FOREST. North to Savannah.\nEast to Wetland. South to\pPlains. West to Marshland.$"

SafariForest_Visitor::
    setvar VAR_0x8004, 5
    goto BlackLedgerSafari_HabitatWarden
    end
SafariForest_Visitor_Text:
    .string "The first thing I look for\nis a half-eaten leaf. Then I\pcheck the branch above it.$"
