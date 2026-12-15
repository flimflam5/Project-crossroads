JohtoAthleticTrack_MapScripts::
    .byte 0
BLPark_Post1::
    lockall
    setvar VAR_TEMP_1, 1
    playse SE_PIN
    msgbox BLPark_Tag1, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Tag1:
    .string "First tag! Run north.$"
BLPark_Post2::
    lockall
    goto_if_ne VAR_TEMP_1, 1, BLPark_Missed
    setvar VAR_TEMP_1, 2
    playse SE_PIN
    msgbox BLPark_Tag2, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Tag2:
    .string "Second tag! Head east.$"
BLPark_Post3::
    lockall
    goto_if_ne VAR_TEMP_1, 2, BLPark_Missed
    setvar VAR_TEMP_1, 3
    playse SE_PIN
    msgbox BLPark_Tag3, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Tag3:
    .string "Third tag! Head south.$"
BLPark_Post4::
    lockall
    goto_if_ne VAR_TEMP_1, 3, BLPark_Missed
    setvar VAR_TEMP_1, 0
    playse SE_PIN
    msgbox BLPark_Tag4, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Tag4:
    .string "Four clean tags! Lap complete.$"
BLPark_Missed::
    setvar VAR_TEMP_1, 0
    msgbox BLPark_Miss, MSGBOX_DEFAULT
    releaseall
    end
BLPark_Miss:
    .string "Missed a post! Start again\nat the bottom left.$"
