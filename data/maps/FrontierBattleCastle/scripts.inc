FrontierBattleCastle_MapScripts::
    .byte 0

FrontierBattleCastle_Drill::
    lockall
    msgbox FrontierBattleCastle_Drill_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, FrontierBattleCastle_Drill_Clear
    msgbox FrontierBattleCastle_Drill_Retry, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleCastle_Drill_Clear:
    playse SE_SUCCESS
    msgbox FrontierBattleCastle_Drill_Answer, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleCastle_Drill_Question:
    .string "You need a cure for sleep.\nWould a Potion work?$"
FrontierBattleCastle_Drill_Answer:
    .string "Right. A Potion restores HP.\nTry an Awakening for sleep.$"
FrontierBattleCastle_Drill_Retry:
    .string "An Awakening wakes a sleeper.\nSave the Potion for lost HP.$"
