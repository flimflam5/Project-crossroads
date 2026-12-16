MahoganyHideout_B3F_MapScripts::
    .byte 0

BlUnder_Player::
    lockall
    msgbox BlUnder_Question, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, BlUnder_Done
    playse SE_PC_ON
    waitse
    msgbox BlUnder_Tape, MSGBOX_DEFAULT
BlUnder_Done:
    releaseall
    end

BlUnder_Question:
    .string "Play the lake recording?$"
BlUnder_Tape:
    .string "Rain on the tin roof. Then a\nvoice counts the waves.$"
