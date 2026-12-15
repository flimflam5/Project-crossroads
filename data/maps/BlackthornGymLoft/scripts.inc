BlackthornGymLoft_MapScripts::
    .byte 0

Summit_LoftCoach::
    msgbox Summit_LoftCoach_Text, MSGBOX_NPC
    end
Summit_LoftCoach_Text:
    .string "Run the colored line. Take the\nfirst turn beside the window,\pthen weave between the\nbenches.$"

Summit_LoftRunner::
    msgbox Summit_LoftRunner_Text, MSGBOX_NPC
    end
Summit_LoftRunner_Text:
    .string "I always cut that last corner.\nThe trainer can hear it when\pmy shoes leave the mat.$"

Summit_LoftStart::
    msgbox Summit_LoftStart_Text, MSGBOX_SIGN
    end
Summit_LoftStart_Text:
    .string "FOOTWORK. Start here facing\nnorth. Stay on the mat until\pyou reach the finish panel.$"

Summit_LoftFinish::
    msgbox Summit_LoftFinish_Text, MSGBOX_SIGN
    end
Summit_LoftFinish_Text:
    .string "FINISH. Walk the clear outer\nlane for a cool down, then\phead back downstairs.$"
