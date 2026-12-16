JohtoRoute32_AlphGate_MapScripts::
    map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, Qa10_EcruteakCity_EastGate_ArrivalFacing_Table
    map_script MAP_SCRIPT_ON_RETURN_TO_FIELD, Qa10_EcruteakCity_EastGate_ArrivalFacing
    .byte 0

Route32Gate_Guide::
    msgbox Route32Gate_GuideText, MSGBOX_NPC
    end
Route32Gate_GuideText:
    .string "West for the RUINS OF ALPH.\n"
    .string "East for ROUTE 32.$"

Route32Gate_Boy::
    msgbox Route32Gate_BoyText, MSGBOX_NPC
    end
Route32Gate_BoyText:
    .string "Do the marks on the stones look\n"
    .string "like letters to you?$"

Route32Gate_Visitor::
    msgbox Route32Gate_VisitorText, MSGBOX_NPC
    end
Route32Gate_VisitorText:
    .string "I came down from VIOLET CITY\n"
    .string "to look at the ruins.$"
