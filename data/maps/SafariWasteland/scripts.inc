SafariWasteland_MapScripts::
    .byte 0

SafariWasteland_Directions::
    msgbox SafariWasteland_Directions_Text, MSGBOX_SIGN
    end
SafariWasteland_Directions_Text:
    .string "WASTELAND. North to Desert.\nEast to Savannah. South to\pMarshland.$"

SafariWasteland_Visitor::
    setvar VAR_0x8004, 9
    goto BlackLedgerSafari_HabitatWarden
    end
SafariWasteland_Visitor_Text:
    .string "Just last year this was bare\nstone. Now look at those\pflowers pushing through the\ncracks.$"
