DragonsDenShrine_MapScripts::
    .byte 0

Summit_Keeper::
    msgbox Summit_Keeper_Text, MSGBOX_NPC
    end
Summit_Keeper_Text:
    .string "Each family brings a lamp. If\nyou stand by the bell, you can\psee them reflected in the\nwater.$"

Summit_ShrineTable::
    msgbox Summit_ShrineTable_Text, MSGBOX_SIGN
    end
Summit_ShrineTable_Text:
    .string "LANTERN SHRINE. Ring the\nlittle bell once for a safe\ptrip home.$"

Summit_Bell::
    lockall
    playse SE_M_HEAL_BELL
    msgbox Summit_BellText, MSGBOX_DEFAULT
    releaseall
    end

Summit_BellText:
    .string "You give the bell a gentle tap.\nThe sound carries over the pools.$"
