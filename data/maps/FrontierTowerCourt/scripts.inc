FrontierTowerCourt_MapScripts::
    .byte 0

FrontierTowerCourt_Drill::
    lockall
    msgbox FrontierTowerCourt_Drill_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, FrontierTowerCourt_Drill_Clear
    msgbox FrontierTowerCourt_Drill_Retry, MSGBOX_DEFAULT
    releaseall
    end
FrontierTowerCourt_Drill_Clear:
    playse SE_SUCCESS
    msgbox FrontierTowerCourt_Drill_Answer, MSGBOX_DEFAULT
    releaseall
    end
FrontierTowerCourt_Drill_Question:
    .string "A target changed to pure Flying.\nCan a Rock move hit it hard?$"
FrontierTowerCourt_Drill_Answer:
    .string "Right. Rock has the advantage\nover Flying.$"
FrontierTowerCourt_Drill_Retry:
    .string "Rock is strong against Flying.\nCheck the chart once more.$"
