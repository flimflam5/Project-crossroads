SafariRockyBeach_MapScripts::
    .byte 0

SafariRockyBeach_Directions::
    msgbox SafariRockyBeach_Directions_Text, MSGBOX_SIGN
    end
SafariRockyBeach_Directions_Text:
    .string "ROCKY BEACH. North to\nMountain. South to Wetland.\pWest to Savannah.$"

SafariRockyBeach_Visitor::
    setvar VAR_0x8004, 4
    goto BlackLedgerSafari_HabitatWarden
    end
SafariRockyBeach_Visitor_Text:
    .string "I know every stone in this\ninlet. That one on the left\phas been getting closer all\nafternoon.$"
