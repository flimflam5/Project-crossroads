FrontierBattleFactory_MapScripts::
    .byte 0

FrontierBattleFactory_Drill::
    lockall
    msgbox FrontierBattleFactory_Drill_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, FrontierBattleFactory_Drill_Clear
    msgbox FrontierBattleFactory_Drill_Retry, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleFactory_Drill_Clear:
    playse SE_SUCCESS
    msgbox FrontierBattleFactory_Drill_Answer, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleFactory_Drill_Question:
    .string "A loaner knows two Fire moves.\nDo you know its type?$"
FrontierBattleFactory_Drill_Answer:
    .string "Right. Check its summary before\nchoosing a partner.$"
FrontierBattleFactory_Drill_Retry:
    .string "Moves can be misleading.\nCheck the summary for its type.$"
