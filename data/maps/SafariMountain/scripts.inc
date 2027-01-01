SafariMountain_MapScripts::
    .byte 0

SafariMountain_Directions::
    msgbox SafariMountain_Directions_Text, MSGBOX_SIGN
    end
SafariMountain_Directions_Text:
    .string "MOUNTAIN. South to Rocky\nBeach. West to Peak.$"

SafariMountain_Visitor::
    setvar VAR_0x8004, 10
    goto BlackLedgerSafari_HabitatWarden
    end
SafariMountain_Visitor_Text:
    .string "I promised myself a rest at\neach bend in the path. I was\ptired before the second one.$"
