SafariPeak_MapScripts::
    .byte 0

SafariPeak_Directions::
    msgbox SafariPeak_Directions_Text, MSGBOX_SIGN
    end
SafariPeak_Directions_Text:
    .string "PEAK. East to Mountain.\nSouth to Savannah. West to\pDesert.$"

SafariPeak_Visitor::
    setvar VAR_0x8004, 3
    goto BlackLedgerSafari_HabitatWarden
    end
SafariPeak_Visitor_Text:
    .string "On a clear day you can count\nthe turns in the trail down\pto the savannah from this\ndeck.$"
