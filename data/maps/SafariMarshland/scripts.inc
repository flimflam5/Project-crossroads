SafariMarshland_MapScripts::
    .byte 0

SafariMarshland_Directions::
    msgbox SafariMarshland_Directions_Text, MSGBOX_SIGN
    end
SafariMarshland_Directions_Text:
    .string "MARSHLAND. North to\nWasteland. East to Forest.\pSouth to Swamp.$"

SafariMarshland_Visitor::
    setvar VAR_0x8004, 7
    goto BlackLedgerSafari_HabitatWarden
    end
SafariMarshland_Visitor_Text:
    .string "Some mornings I can stand\nright here and hear three\pdifferent calls. One from\neach pool.$"
