SafariDesert_MapScripts::
    .byte 0

SafariDesert_Directions::
    msgbox SafariDesert_Directions_Text, MSGBOX_SIGN
    end
SafariDesert_Directions_Text:
    .string "DESERT. East to Peak. South\nto Wasteland.$"

SafariDesert_Visitor::
    setvar VAR_0x8004, 8
    goto BlackLedgerSafari_HabitatWarden
    end
SafariDesert_Visitor_Text:
    .string "I tie a strip of cloth to\nthe canteen so I can find it\pin the sand. The wind erases\ntracks in minutes.$"
