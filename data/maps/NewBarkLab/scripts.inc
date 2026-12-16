NewBarkLab_MapScripts::
    .byte 0

NewBarkLab_Assistant::
    msgbox NewBarkLab_Assistant_Text, MSGBOX_NPC
    end
NewBarkLab_Assistant_Text:
    .string "We compare the field notes here\nwith samples from around JOHTO.$"

NewBarkLab_Shelf::
    msgbox NewBarkLab_Shelf_Text, MSGBOX_SIGN
    end
NewBarkLab_Shelf_Text:
    .string "Survey notebooks are sorted by\nroute and collection date.$"
