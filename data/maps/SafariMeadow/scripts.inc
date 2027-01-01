SafariMeadow_MapScripts::
    .byte 0

SafariMeadow_Directions::
    msgbox SafariMeadow_Directions_Text, MSGBOX_SIGN
    end
SafariMeadow_Directions_Text:
    .string "MEADOW. North to Wetland.\nWest to Plains.$"

SafariMeadow_Visitor::
    setvar VAR_0x8004, 1
    goto BlackLedgerSafari_HabitatWarden
    end
SafariMeadow_Visitor_Text:
    .string "A bee flew right past my\nlunch. It must have found\psomething sweeter on the\neast bank.$"
