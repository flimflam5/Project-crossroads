SafariSavannah_MapScripts::
    .byte 0

SafariSavannah_Directions::
    msgbox SafariSavannah_Directions_Text, MSGBOX_SIGN
    end
SafariSavannah_Directions_Text:
    .string "SAVANNAH. North to Peak.\nEast to Rocky Beach. South\pto Forest. West to\nWasteland.$"

SafariSavannah_Visitor::
    setvar VAR_0x8004, 2
    goto BlackLedgerSafari_HabitatWarden
    end
SafariSavannah_Visitor_Text:
    .string "We used to count visitors to\nthe pool. Then we found a\pset of prints with no\nmatching tracks out!$"
