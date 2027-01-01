SafariWetland_MapScripts::
    .byte 0

SafariWetland_Directions::
    msgbox SafariWetland_Directions_Text, MSGBOX_SIGN
    end
SafariWetland_Directions_Text:
    .string "WETLAND. North to Rocky\nBeach. South to Meadow. West\pto Forest.$"

SafariWetland_Visitor::
    setvar VAR_0x8004, 6
    goto BlackLedgerSafari_HabitatWarden
    end
SafariWetland_Visitor_Text:
    .string "The pool to the west dries\nup first. I take a sample\pfrom each side before the\nrains return.$"
