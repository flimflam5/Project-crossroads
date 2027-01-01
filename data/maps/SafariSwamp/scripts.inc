SafariSwamp_MapScripts::
    .byte 0

SafariSwamp_Directions::
    msgbox SafariSwamp_Directions_Text, MSGBOX_SIGN
    end
SafariSwamp_Directions_Text:
    .string "SWAMP. North to Marshland.\nEast to Plains.$"

SafariSwamp_Visitor::
    setvar VAR_0x8004, 11
    goto BlackLedgerSafari_HabitatWarden
    end
SafariSwamp_Visitor_Text:
    .string "Wait for the ripples to\nfade. When the water is\pstill, you can see the sky\nunder the planks.$"
