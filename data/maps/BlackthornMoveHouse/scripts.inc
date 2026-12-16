BlackthornMoveHouse_MapScripts::
    .byte 0

Summit_Visitor::
    msgbox Summit_Visitor_Text, MSGBOX_NPC
    end
Summit_Visitor_Text:
    .string "My partner knows four moves.\nDeciding which one to forget\ptakes longer than the walk\nhere.$"

Summit_MoveBoard::
    msgbox Summit_MoveBoard_Text, MSGBOX_SIGN
    end
Summit_MoveBoard_Text:
    .string "The left desk takes one HEART\nSCALE for a remembered move.\pThere is no fee for\nforgetting.$"

Summit_MoveTutor::
    lockall
    faceplayer
    msgbox Summit_MoveTutorIntro, MSGBOX_DEFAULT
    goto FallarborTown_MoveRelearnersHouse_EventScript_AskTeachMove

Summit_MoveTutorIntro:
    .string "Has a friend forgotten a move?\nBring me a HEART SCALE and I can\lhelp them remember.$"

Summit_MoveDeleter::
    lockall
    faceplayer
    msgbox Summit_ForgetIntro, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, YES, LilycoveCity_MoveDeletersHouse_EventScript_ChooseMonAndMoveToForget
    goto LilycoveCity_MoveDeletersHouse_EventScript_ComeAgain

Summit_ForgetIntro:
    .string "I'm the MOVE DELETER.\nShould I help a POKéMON\lforget a move?$"
