FrontierBattleArcade_MapScripts::
    .byte 0

FrontierBattleArcade_Drill::
    lockall
    msgbox FrontierBattleArcade_Drill_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, FrontierBattleArcade_Drill_Clear
    msgbox FrontierBattleArcade_Drill_Retry, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleArcade_Drill_Clear:
    playse SE_SUCCESS
    msgbox FrontierBattleArcade_Drill_Answer, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleArcade_Drill_Question:
    .string "The dial shows SUN.\nDoes Water gain power?$"
FrontierBattleArcade_Drill_Answer:
    .string "Right. Ordinary sun favors\nFire attacks instead.$"
FrontierBattleArcade_Drill_Retry:
    .string "Sun weakens Water moves.\nTry the rain dial next time.$"
