GoldenrodRelayRoom_MapScripts::
    .byte 0

Canal_Test::
    lockall
    msgbox Canal_TestText, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, Canal_Done
    playse SE_PC_ON
    waitse
    delay 20
    playse SE_PC_LOGIN
    waitse
    msgbox Canal_Reply, MSGBOX_DEFAULT
Canal_Done:
    releaseall
    end
Canal_TestText:
    .string "Send a test pulse to the tower?$"
Canal_Reply:
    .string "Return signal received!\nAll three lamps are steady.$"
Canal_Chime::
    lockall
    playfanfare MUS_OBTAIN_ITEM
    waitfanfare
    releaseall
    end
