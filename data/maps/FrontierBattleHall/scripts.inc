FrontierBattleHall_MapScripts::
    .byte 0

FrontierBattleHall_Drill::
    lockall
    msgbox FrontierBattleHall_Drill_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, FrontierBattleHall_Drill_Clear
    msgbox FrontierBattleHall_Drill_Retry, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleHall_Drill_Clear:
    playse SE_SUCCESS
    msgbox FrontierBattleHall_Drill_Answer, MSGBOX_DEFAULT
    releaseall
    end
FrontierBattleHall_Drill_Question:
    .string "Your rival always moves first.\nCan priority change that?$"
FrontierBattleHall_Drill_Answer:
    .string "Yes. Compare priority before\ncomparing Speed.$"
FrontierBattleHall_Drill_Retry:
    .string "A higher priority move can go\nfirst even at lower Speed.$"
