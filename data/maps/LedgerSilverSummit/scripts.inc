LedgerSilverSummit_MapScripts::
    .byte 0

Summit_Climber::
    msgbox Summit_Climber_Text, MSGBOX_NPC
    end
Summit_Climber_Text:
    .string "Those two trails meet again at\nthe ladder. Take the eastern\pone for a view of the firs.$"

Summit_Marker::
    msgbox Summit_Marker_Text, MSGBOX_SIGN
    end
Summit_Marker_Text:
    .string "SILVER SUMMIT. Snow has nearly\ncovered the names cut into the\ppost.$"

Summit_Return::
    msgbox Summit_Return_Text, MSGBOX_SIGN
    end
Summit_Return_Text:
    .string "SILVER CAVERN. The ladder\nreturns to the sheltered\poutlook.$"
